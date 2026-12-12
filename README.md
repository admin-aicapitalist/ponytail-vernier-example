# Ponytail x Vernier: what a review loop will cost, before it runs

[Ponytail](https://github.com/DietrichGebert/ponytail)'s `/ponytail-task-to-pr` turns a ticket into
a reviewed pull request. It writes the code and tests and opens the PR. Then a fresh review agent
reads the whole PR, the main agent fixes what it found, and this repeats for up to 10 rounds until
a reviewer finds nothing. Nobody watches it run, so nobody sees what a task costs until the bill.

The [Vernier plugin for Claude Code](https://github.com/admin-aicapitalist/claude-code-vernier)
forecasts the **whole loop** before it starts, and checks it at every round. Version 0.10.0
ships the forecast measured here. This repo is the test. Ponytail built a small todo app here from GitHub issues: every forecast was
logged before its loop ran, then compared with what the loop actually cost.

## What you see

When a prompt runs `/ponytail-task-to-pr`, the plugin shows this before any code is written. The
text is task 20's message as the plugin logged it; `claude -p` shows nothing on screen:

```
Vernier spend check: review loop (ponytail-task-to-pr) on claude-sonnet-5-5: whole loop about 0.2% of
your five-hour window (0.1% to 0.8%), USD 0.26 list price (0.086 to 1.43): write, then 2 rounds
expected (1 to 3.3; 8 finished loops on this machine) of a review agent (about USD 0.062) and a fix
turn (about USD 0.031).
```

The forecast has three numbers:
- **Expected** (0.26 here) is the cost of the typical number of rounds, with each part (the write
  turn, a review agent, a fix turn) at its typical size.
- **Low** (0.086) is every part at its small end and a single round.
- **High** (1.43) is every part at its large end and the rounds at the 90th percentile of past
  loops.

The range is wide on purpose, so a loop is rarely above it. It is not calibrated to cover a set
share of loops. The useful number is the expected one.

At each review round from the second, it shows what has been spent and what is left. In task 20
the loop had passed its expected forecast before round 3, so Claude Code asked before that round's
review agent started. This is the loop's part of the question as logged; in the question it is
followed by the review agent's own forecast:

```
Vernier spend check: review loop round 3: spent USD 0.36 so far (0.2% of the window) of a forecast
USD 0.26 list price (0.086 to 1.43); about USD 0.12 more expected (1 round(s) at about USD 0.12).
Findings by round: 1, 1. Over the expected forecast.
```

It **asks** in three cases:
- the loop would take your five-hour window past your mark (80% by default);
- the loop has spent more than its expected forecast;
- the findings have not dropped for two rounds.

Otherwise it only tells you. Only the second case happened in these runs (tasks 16 and 20).

## Use it

In Claude Code, install both plugins (Ponytail is MIT):

```
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
/plugin marketplace add admin-aicapitalist/claude-code-vernier
/plugin install vernier@vernier        (paste a free key from https://api.aicapitalist.net/signup)
```

Then run a task as usual: `/ponytail-task-to-pr https://github.com/you/repo/issues/12`. Nothing in
Ponytail changes.

The forecast learns from your own finished loops:
- For each part (the write turn, a review, a fix turn), it learns the steps, the request sizes and
  the cache share. It uses loops on the same model first, then loops on any model.
- After 3 loops, it also learns the number of rounds, pooled over all models.
- Before your first loop, it uses your machine's recent agent runs on that model, or failing that
  the Vernier API's forecast of the task.

## Forecast vs actual

Each task is one `/ponytail-task-to-pr` run on one GitHub issue, with the current forecast (loop
model v3). Amounts are USD at API list price; on a plan (Pro, Max) they measure use, not a bill.
Every forecast was logged before its loop started. Earlier versions of the forecast, and why they
changed, are in [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md).

| Task | Model | Forecast (low / expected / high) | Actual | Actual / expected | Rounds forecast | Rounds actual | Claude Code's own total |
|---|---|---|---|---|---|---|---|
| [#15](../../issues/15) search | Haiku 5.5 | 0.005 / **0.016** / 0.084 | **0.025** | 1.57 | 2 (1 to 3.2) | 1 | 0.025 |
| [#16](../../issues/16) repeating todos | Haiku 5.5 | 0.011 / **0.032** / 0.16 | **0.053** | 1.68 | 2 (1 to 3) | 3 | 0.053 |
| [#19](../../issues/19) priority marks | Sonnet 5.5 | 0.087 / **0.27** / 1.47 | **0.29** | 1.09 | 2 (1 to 3.4) | 2 | 0.29 |
| [#20](../../issues/20) iCalendar export | Sonnet 5.5 | 0.086 / **0.26** / 1.43 | **0.48** | 1.82 | 2 (1 to 3.3) | 3 | 0.48 |
| [#2](../../issues/2) due dates, overdue filter | Sonnet 5.5 | 0.098 / **0.28** / 1.44 | **0.37** | 1.34 | 2 (1 to 3.2) | 2 | 0.37 |
| [#3](../../issues/3) SQLite storage | Sonnet 5.5 | 0.099 / **0.28** / 1.41 | **0.51** | 1.83 | 2 (1 to 3.1) | 3 | 0.51 |
| [#5](../../issues/5) edit a title | Sonnet 5.5 | 0.10 / **0.28** / 1.37 | **0.25** | 0.90 | 2 (1 to 3) | 1 | 0.25 |
| [#6](../../issues/6) /stats | Sonnet 5.5 | 0.099 / **0.28** / 1.37 | **0.31** | 1.13 | 2 (1 to 3) | 2 | 0.31 |

How to read it:
- **Within 2x, mostly low.** All 8 tasks cost between 0.90x and 1.83x the expected. 7 of 8 cost
  more than expected. The 6 Sonnet tasks together: USD 2.21 actual against 1.65 expected (1.34x).
  The 2x bar was chosen after seeing the first results.
- **On Sonnet, most of the spread is the number of rounds.** Every task forecast 2 rounds. The
  two that needed 3 came in at 1.82x and 1.83x, the one that needed 1 at 0.90x, and the three
  that needed 2 at 1.09x to 1.34x. How many rounds a reviewer will ask for is the hard part to
  know in advance.
- **Haiku borrowed from Sonnet.** No Haiku loop had finished before #15 and #16, so their forecasts
  used the Sonnet loops' sizes at Haiku's prices. Haiku took more of everything: about twice the
  steps in the write turn (11 to 12, Sonnet 6 to 9), and 2 to 3 times the output per review step.
  Its own loops are now in the history, so the next Haiku forecast uses them; that is not yet
  measured.
- **The range.** Every actual was inside its range, but the ranges are wide (high is 14x to 17x
  low), so that is weak evidence; the ratios say more.
- **The sample.** These are 8 tasks, not independent: each loop adds to the history the next
  forecast learns from. Before them, 5 Sonnet loops on this machine were in the history.
- **The test set changed after a look.** #2, #3, #5 and #6 were the planned Sonnet tasks. They
  waited on an unmerged PR, so after the Haiku results two independent issues (#19, #20) were
  written and run first; the four planned ones ran once the PR was merged. All issues were written
  by the agent running the test.

Per round, for every task (forecast and actual for each review agent and fix turn, and what the
check said at each round): [results/summary.md](results/summary.md). The PRs Ponytail opened are
this repo's pull requests, with every review round and every reply on them.

## How it was measured

- `run/run_task.sh <issue> <label>` runs one task headless:
  `claude -p "/ponytail:ponytail-task-to-pr <issue url>" --model sonnet` (or `haiku`), with
  Ponytail v5.4.0 and the Vernier plugin loaded. The prompt approves the plan, so Ponytail does not
  wait for a go. Any question the plugin asks is answered yes and logged in `asked.jsonl`. The
  script's changes are in the log.
- The forecast is the plugin's `loop_forecast` log entry, kept in
  `results/<task>/vernier-log.jsonl`. Each was written within 2 seconds of its task starting,
  before the first line of code.
- `measure/measure.py` prices every model response in the session's own transcripts (the main
  thread and each subagent) at list price. The write turn is the main thread before the first
  review agent. A round is its review agent plus the main thread's fix turn until the next review
  starts. Its total matches Claude Code's own `total_cost_usd` to five decimals on every run. The
  plugin splits a task into parts slightly differently: totals agree, but a part can differ by
  about a cent.
- Prices come from the Vernier API's list. They were checked against Anthropic's model list on Dec
  12, 2026. Sonnet 5.5 is USD 2 / 10 per million tokens, with cache reads at 0.10. Haiku 5.5 is
  0.10 / 0.50, or 0.50 / 2.50 for a request above 100k tokens. The largest Haiku request was
  61k tokens (task 16; `max_request_tokens` in each `measured.json`), so the higher tier never
  applied.
- Tasks ran one at a time, in one state folder, so each forecast learned from the loops before
  it, as it would on your machine. The 5 earlier loops in that history were edited by hand once
  (the log says how), which a user would not do.

## What this does not show

- This is an example, not a validation: 8 small tasks in one repo on one machine.
- The tasks are small, so each loop cost cents. A larger task has a larger write turn and more
  context per fix turn. The forecast scales with what it learns, but no large task was run here.
- Two of the three asks did not happen here. The window ask needs the plan's usage, and
  `claude -p` has no status line to read it from. No loop stalled long enough for the stall ask.
- The share of the five-hour window uses the rate the plugin learned on this machine (USD 1.72 per
  1%), given by hand for the same reason.
- Several loops at once are counted together by the plugin. That is covered by its unit tests,
  not by these runs, which went one at a time.
- Ponytail's reviewers ran in the background here. A reviewer in the foreground is read in the
  same way, but no run here had one.
