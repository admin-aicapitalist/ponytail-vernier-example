#!/usr/bin/env bash
# One measured Ponytail task: /ponytail-task-to-pr on a GitHub issue of this repo, headless, with the
# Vernier plugin loaded. Usage: run/run_task.sh <issue number> <label, e.g. task-1>
#
# Needs: claude logged in, gh signed in, PONYTAIL (a checkout of DietrichGebert/ponytail v5.4.0),
# VERNIER (a checkout of claude-code-vernier 0.10.0+), a Vernier API key in VERNIER_API_KEY or
# VERNIER_KEY_FILE. Everything the run leaves goes to results/<label>/.
set -euo pipefail
ISSUE=${1:?issue number}; LABEL=${2:?label}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PONYTAIL=${PONYTAIL:?path to ponytail}; VERNIER=${VERNIER:?path to claude-code-vernier}
OUT="$ROOT/results/$LABEL"; mkdir -p "$OUT"
REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner)
export VERNIER_API_KEY=${VERNIER_API_KEY:-$(cat "${VERNIER_KEY_FILE:?key file}")}
# one state folder for the whole experiment: loops learned in task 1 count in task 2
export VERNIER_STATE_DIR=${VERNIER_STATE_DIR:-$ROOT/results/state}
MODEL=${MODEL:-sonnet}   # sonnet or haiku
export VERNIER_LOOP_MODEL=claude-$MODEL-5-5
# what 1% of the five-hour window costs, learned by the plugin on this machine (claude -p has no status line to learn it)
export VERNIER_USD_PER_PCT=${VERNIER_USD_PER_PCT:-1.72}
export E2E_ASKED="$OUT/asked.jsonl" E2E_ANSWERS='[]'   # every question the person would see: allowed, logged
mkdir -p "$VERNIER_STATE_DIR"
cat > "$OUT/mcp.json" <<JSON
{"mcpServers": {"person": {"command": "python3", "args": ["$VERNIER/e2e/person.py"]}}}
JSON
PROMPT="/ponytail:ponytail-task-to-pr https://github.com/$REPO/issues/$ISSUE
The plan is approved: go ahead without waiting for a go. Pushing the branch, opening the PR, posting the reviews, and replying to and resolving comments on GitHub are approved."
git -C "$ROOT" checkout -q main && git -C "$ROOT" pull -q --ff-only
date -u +%FT%TZ > "$OUT/started"
cd "$ROOT"
claude -p "$PROMPT" --model "$MODEL" --output-format json \
  --plugin-dir "$PONYTAIL" --plugin-dir "$VERNIER" \
  --setting-sources project --strict-mcp-config --mcp-config "$OUT/mcp.json" \
  --permission-mode acceptEdits --allowedTools "Bash Read Edit Write Glob Grep Agent Skill TodoWrite" \
  --permission-prompt-tool mcp__person__answer > "$OUT/claude.json"
date -u +%FT%TZ > "$OUT/ended"
SID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['session_id'])" "$OUT/claude.json")
python3 - "$VERNIER_STATE_DIR/log.jsonl" "$SID" "$OUT/vernier-log.jsonl" <<'PY'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
with open(sys.argv[3], "w") as f:
    for r in rows:
        if r.get("session_id") == sys.argv[2]:
            r.pop("account", None)
            f.write(json.dumps(r) + "\n")
PY
echo "$SID" > "$OUT/session_id"
echo "done: $LABEL session $SID"
