"""Forecast against actual, per task and per round, from Claude Code's own transcripts.

    VERNIER=<claude-code-vernier checkout> VERNIER_API_KEY=... python3 measure/measure.py task-1 task-2 ...

For each results/<task>/ (written by run/run_task.sh):
- the forecast: the plugin's `loop_forecast` event for the session (logged when the prompt was
  submitted, before any code was written), and its `loop_round` checks;
- the actual: every model response of the session (main thread and each subagent), priced at list
  price with the same prices the plugin uses, split into the write turn (main thread before the
  first review agent) and rounds (round N = its review agent + the main thread's fix turn until the
  next review agent starts);
- Claude Code's own total for the run (`total_cost_usd` in claude.json), as a cross-check.
Writes results/<task>/measured.json and results/summary.md.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(os.environ["VERNIER"]) / "hooks"))
import vernier_breakdown as b  # noqa: E402
import vernier_loop as loops  # noqa: E402


VERSIONS = {"task-1": "v1", "task-7": "v2", "task-8": "v2", "task-9": "v2", "task-10": "v2"}  # EXPERIMENT_LOG.md


def scrub(root: Path) -> None:
    """Replace this machine's home folder with ~ in a task's files: the repo is public."""
    home = str(Path.home())
    for f in root.glob("*"):
        if f.is_file() and f.suffix in (".json", ".jsonl", ".md"):
            text = f.read_text(errors="replace")
            if home in text:
                f.write_text(text.replace(home, "~"))


def duration_min(task: str) -> float | None:
    """Wall clock from the run script's own start and end stamps (None if the end was lost)."""
    from datetime import datetime

    try:
        t = [datetime.fromisoformat((ROOT / "results" / task / n).read_text().strip().replace("Z", "+00:00")) for n in ("started", "ended")]
    except (OSError, ValueError):
        return None
    return round((t[1] - t[0]).total_seconds() / 60, 1)


def run_model(log: list[dict]) -> str | None:
    return next((e.get("model") for e in log if e.get("event") == "loop_forecast"), None)


def session_files(sid: str) -> tuple[Path, list[Path]]:
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    main = next(base.glob(f"*/{sid}.jsonl"))
    return main, sorted((main.parent / sid / "subagents").glob("agent-*.jsonl"))


def max_request(files: list[Path]) -> int:
    """The largest single request in the run, in input tokens (cache reads and writes included):
    a Haiku 5.5 request above 100k is priced at its higher tier."""
    top = 0
    for f in files:
        for line in f.read_text(errors="replace").splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            u = (d.get("message") or {}).get("usage") if d.get("type") == "assistant" else None
            if u:
                top = max(top, sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")))
    return top


def review_calls(main: Path) -> list[dict]:
    """The review agents the main thread started, in order: their tool use id, start and end."""
    calls, ends = [], {}
    for line in main.read_text(errors="replace").splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        ts = b._utc(d.get("timestamp"))
        for blk in (d.get("message") or {}).get("content") or []:
            if not isinstance(blk, dict):
                continue
            if (
                blk.get("type") == "tool_use" and blk.get("name") in ("Agent", "Task") and loops.is_review(blk.get("input") or {})
                and ts > 0 and blk["id"] not in {c["id"] for c in calls}  # a log can hold a call twice, once with no time
            ):
                calls.append({"id": blk["id"], "start": ts, "prompt": str((blk.get("input") or {}).get("prompt") or "")})
            if blk.get("type") == "tool_result":
                ends.setdefault(blk.get("tool_use_id"), ts)
    for c in calls:
        c["end"] = ends.get(c["id"])
        c["findings"] = loops.findings(loops.answer_text(str(main), c["id"]))
    return calls


def measure(task: str, table: dict) -> dict:
    out_dir = ROOT / "results" / task
    sid = (out_dir / "session_id").read_text().strip()
    cc = json.loads((out_dir / "claude.json").read_text())
    log = [json.loads(x) for x in (out_dir / "vernier-log.jsonl").read_text().splitlines() if x.strip()]
    fc = next((e for e in log if e["event"] == "loop_forecast"), None)
    checks = [e for e in log if e["event"] == "loop_round"]
    main, subs = session_files(sid)
    reviews = review_calls(main)
    starts = [r["start"] for r in reviews]

    def round_of(ts: float) -> int:  # 0: the write turn
        return sum(1 for s in starts if ts >= s)

    cost = {}
    seen = set()
    for r in b.read_file(main)["rows"]:
        if r[b.ID] in seen:
            continue
        seen.add(r[b.ID])
        k = round_of(r[b.TS])
        cost.setdefault(k, {"main": 0.0, "review": 0.0, "other_agents": 0.0})["main"] += b.usd(r, table) or 0.0
    for f in subs:
        rows = b.read_file(f)["rows"]
        if not rows:
            continue
        # the subagent's .meta.json names the tool call that started it
        is_review = b.v.read_json(f.with_name(f.stem + ".meta.json"), {}).get("toolUseId") in {rv["id"] for rv in reviews}
        for r in rows:
            if r[b.ID] in seen:
                continue
            seen.add(r[b.ID])
            k = round_of(r[b.TS])
            cost.setdefault(k, {"main": 0.0, "review": 0.0, "other_agents": 0.0})["review" if is_review else "other_agents"] += b.usd(r, table) or 0.0
    total = sum(sum(c.values()) for c in cost.values())
    rounds = []
    for i, rv in enumerate(reviews, 1):
        c = cost.get(i, {"main": 0.0, "review": 0.0, "other_agents": 0.0})
        chk = next((e for e in checks if e.get("round") == i and "left" in e), None)
        rounds.append({
            "round": i, "findings": rv["findings"], "review_usd": c["review"], "fix_usd": c["main"] + c["other_agents"],
            "usd": sum(c.values()), "check": chk and {k: chk[k] for k in ("spent", "left", "over", "stalled") if k in chk},
        })
    write = cost.get(0, {"main": 0.0, "review": 0.0, "other_agents": 0.0})
    res = {
        "task": task, "session_id": sid, "model_version": VERSIONS.get(task, "v3"), "run_model": run_model(log),
        "forecast": fc and {"usd": fc["usd"], "rounds": fc["rounds"], "per": fc["per"], "sources": fc.get("sources"), "ts": fc["ts"], "usd_per_pct": fc.get("usd_per_pct"), "message": fc.get("message")},
        "round_messages": [e.get("message") for e in checks if e.get("message")],
        "actual": {"usd": total, "rounds": len(reviews), "write_usd": sum(write.values()), "rounds_detail": rounds},
        "claude_code_total_usd": cc.get("total_cost_usd"), "duration_min": duration_min(task), "max_request_tokens": max_request([main, *subs]),
        "asked": [json.loads(x) for x in (out_dir / "asked.jsonl").read_text().splitlines()] if (out_dir / "asked.jsonl").exists() else [],
    }
    (out_dir / "measured.json").write_text(json.dumps(res, indent=2) + "\n")
    return res


def d(x: float) -> str:
    """Three decimals under USD 0.10 (Haiku tasks cost cents), else two."""
    return f"{x:.3f}" if abs(x) < 0.1 else f"{x:.2f}"


def verdict(f: dict, actual: float) -> str:
    u = f["usd"]
    inside = u["low"] <= actual <= u["high"]
    ratio = actual / u["expected"] if u["expected"] else float("inf")
    return f"{'inside' if inside else 'OUTSIDE'} the range; actual / expected {ratio:.2f}x"


def summary(results: list[dict]) -> str:
    lines = ["# Forecast vs actual", "", "USD at API list price (on a plan: what the same use would cost on the API).", "",
             "| Task | Model | Loop model | Forecast (low / expected / high) | Actual | Rounds forecast | Rounds actual | Claude Code's total | Verdict |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        f, a = r["forecast"], r["actual"]
        if not f:
            lines.append(f"| {r['task']} | {r['model_version']} | no forecast logged | {d(a['usd'])} | | {a['rounds']} | {r['claude_code_total_usd']} | |")
            continue
        u, rd = f["usd"], f["rounds"]
        lines.append(
            f"| {r['task']} | {(r['run_model'] or '').replace('claude-', '')} | {r['model_version']} | {d(u['low'])} / **{d(u['expected'])}** / {d(u['high'])} | **{d(a['usd'])}** | "
            f"{rd['expected']:g} ({rd['low']:g} to {rd['high']:g}) | {a['rounds']} | {d(r['claude_code_total_usd']) if r['claude_code_total_usd'] is not None else 'lost'} | {verdict(f, a['usd'])} |"
        )
    for r in results:
        f, a = r["forecast"], r["actual"]
        lines += ["", f"## {r['task']}", "", f"Write turn: forecast {d(f['per']['write']['expected'])}, actual {d(a['write_usd'])}." if f else "",
                  "", "| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |", "|---|---|---|---|---|---|"]
        for rd in a["rounds_detail"]:
            chk = rd["check"]
            c = f"{d(chk['spent'])} / {d(chk['left'])}" + (" ASKED" if chk.get("over") or chk.get("stalled") else "") if chk else "(round 1: forecast only)"
            fr = f["per"]["review"]["expected"] if f else 0
            ff = f["per"]["fix"]["expected"] if f else 0
            lines.append(f"| {rd['round']} | {rd['findings']} | {d(fr)} / {d(rd['review_usd'])} | {d(ff)} / {d(rd['fix_usd'])} | {d(rd['usd'])} | {c} |")
    return "\n".join(lines) + "\n"


def main(tasks: list[str]) -> int:
    table, src = b.prices()
    if not table:
        sys.exit(f"no prices: {src}")
    results = [measure(t, table) for t in tasks]
    text = summary(results)
    (ROOT / "results" / "summary.md").write_text(text)
    for d in (ROOT / "results").glob("task-*"):
        scrub(d)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
