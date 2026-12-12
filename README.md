# Ponytail x Vernier: what a review loop will cost, before it runs

[Ponytail](https://github.com/DietrichGebert/ponytail)'s `/ponytail-task-to-pr` turns a ticket into
a reviewed pull request. It writes the code and tests and opens the PR. Then a fresh review agent
reads the whole PR, the main agent fixes what it found, and this repeats for up to 10 rounds until
a reviewer finds nothing. Nobody watches it run, so nobody sees what a task costs until the bill.

The [Vernier plugin for Claude Code](https://github.com/admin-aicapitalist/claude-code-vernier)
forecasts the **whole loop** before it starts, and checks it at every round. Version 0.10.0
ships loop model v3; the earlier models, v1 and v2, were only ever on an unreleased branch. This
repo is the test. Ponytail built a small todo app here from GitHub issues: every forecast was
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

Every task is one `/ponytail-task-to-pr` run on one GitHub issue. Amounts are USD at API list
price; on a plan (Pro, Max) they measure use, not a bill. The forecast changed twice during the
test (v1 to v3). Each version is scored only on tasks that started after it was committed. The
times are in [EXPERIMENT_LOG.md](EXPERIMENT_LOG.md), taken from commit times, run files and issue
creation times.

| Task | Model | Forecast | Forecast (low / expected / high) | Actual | Actual / expected | Rounds forecast | Rounds actual | Claude Code's own total |
|---|---|---|---|---|---|---|---|---|
| [#1](../../issues/1) todo API | Sonnet 5.5 | v1 | 1.60 / **13.18** / 48.04 | **0.68** | 0.05 (below low) | 5.5 (1 to 10) | 4 | 0.68 |
| [#7](../../issues/7) Markdown export | Sonnet 5.5 | v2 | 0.16 / **1.19** / 7.41 | **0.29** | 0.24 | 5.5 (1 to 10) | 2 | 0.29 |
| [#8](../../issues/8) dates in words | Sonnet 5.5 | v2 | 0.15 / **0.93** / 5.76 | **0.29** | 0.31 | 5.5 (1 to 10) | 2 | 0.29 |
| [#9](../../issues/9) sort by next | Sonnet 5.5 | v2 | 0.22 / **0.40** / 2.29 | **0.17** | 0.42 (below low) | 2 (2 to 3.6) | 1 | 0.17 |
| [#10](../../issues/10) CLI | Sonnet 5.5 | v2 | 0.16 / **0.40** / 2.16 | **0.32** | 0.79 | 2 (1.3 to 3.4) | 2 | lost (see log) |
| [#15](../../issues/15) search | Haiku 5.5 | v3 | 0.005 / **0.016** / 0.084 | **0.025** | 1.57 | 2 (1 to 3.2) | 1 | 0.025 |
| [#16](../../issues/16) repeating todos | Haiku 5.5 | v3 | 0.011 / **0.032** / 0.16 | **0.053** | 1.68 | 2 (1 to 3) | 3 | 0.053 |
| [#19](../../issues/19) priority marks | Sonnet 5.5 | v3 | 0.087 / **0.27** / 1.47 | **0.29** | 1.09 | 2 (1 to 3.4) | 2 | 0.29 |
| [#20](../../issues/20) iCalendar export | Sonnet 5.5 | v3 | 0.086 / **0.26** / 1.43 | **0.48** | 1.82 | 2 (1 to 3.3) | 3 | 0.48 |

How to read it:
- **v3, the current forecast, is low.** Each of its 4 tasks cost more than expected: 1.09x and
  1.82x on Sonnet, 1.57x and 1.68x on Haiku. The two Haiku tasks borrowed their part sizes from
  the Sonnet loops, because no Haiku loop had finished. Haiku's fix turns took more steps.
- **v2 was high.** All 4 of its tasks cost less than expected, by 0.24x to 0.79x. Its first two
  still used a flat guess of 5.5 rounds.
- **v1 was 19x high.**
- **The range.** Each actual was inside its range except task 1 (v1) and task 9 (v2). With ranges
  this wide (v3's high end is 14x to 17x its low end), that is weak evidence; the ratios say more.
- **The sample.** These are 4 tasks per version at most, and the tasks are not independent: each
  loop adds to the history the next forecast learns from.

What changed, and why:
- **v1 to v2.** The prices were right; the step counts were wrong. v1 counted Ponytail's own
  instructions (about 6,000 characters) as the task. It also used a general step model that
  expects 15 to 18 steps from a review agent, where these took 3 to 5. v2 takes steps and sizes from
  this machine's finished loops.
- **v2 to v3.** v2 set the low end of the rounds from past loops. Task 9 ended after one round and
  fell under it, so the low end is now always one round. v3 also learns each part's cache share:
  fix turns read about 97% of their input from the cache, where the estimate had assumed 80%.

The test set for v3 changed after a look. The set fixed when v3 was committed was #15 and #16 on
Haiku, then #2, #3, #5 and #6 on Sonnet. Those four build on PR #4, which was not merged in time.
After the Haiku results, two independent issues were written for Sonnet instead (#19, #20). All
issues were written by the agent running the test.

What would make v3 good enough was not set before the runs. The bar used here was chosen after
seeing v3's worst ratio (1.82): the expected value within 2x of the actual. All 4 v3 tasks meet it,
just; v2 meets it on 1 of 4. The bias is one-sided (low), so widening the range would not help. Part
of it should go as the history grows, because the Haiku tasks borrowed Sonnet's part sizes, and
Haiku's own loops replace them once they finish. Whether that removes the bias on Sonnet as well
is a hypothesis to test on more tasks.

Per round, for every task (forecast and actual for each review agent and fix turn, and what the
check said at each round): [results/summary.md](results/summary.md). The PRs Ponytail opened are
this repo's pull requests, with every review round and every reply on them.

## How it was measured

- `run/run_task.sh <issue> <label>` runs one task headless:
  `claude -p "/ponytail:ponytail-task-to-pr <issue url>" --model sonnet` (or `haiku`), with
  Ponytail v5.4.0 and the Vernier plugin loaded. The prompt approves the plan, so Ponytail does not
  wait for a go. Any question the plugin asks is answered yes and logged in `asked.jsonl`. The
  script changed between runs; the log says how.
- The forecast is the plugin's `loop_forecast` log entry, kept in
  `results/<task>/vernier-log.jsonl`. Each was written within 2 seconds of its task starting,
  before the first line of code.
- `measure/measure.py` prices every model response in the session's own transcripts (the main
  thread and each subagent) at list price. The write turn is the main thread before the first
  review agent. A round is its review agent plus the main thread's fix turn until the next review
  starts. Its total matches Claude Code's own `total_cost_usd` to five decimals on all 8 runs where
  that figure was kept. The plugin splits a task into parts slightly differently. Totals agree, but
  a part can differ by about a cent.
- Prices come from the Vernier API's list. They were checked against Anthropic's model list on Dec
  12, 2026. Sonnet 5.5 is USD 2 / 10 per million tokens, with cache reads at 0.10. Haiku 5.5 is
  0.10 / 0.50, or 0.50 / 2.50 for a request above 100k tokens. The largest Haiku request was
  61k tokens (task 16; `max_request_tokens` in each `measured.json`), so the higher tier never
  applied.
- Tasks ran one at a time, in one state folder, so each forecast could learn from the loops before
  it. Two things were done by hand, which a user would not do:
  - Task 1's loop was closed by hand after a bug fix, so that it counted as history.
  - The 5 loops before v3 had their per-part shapes, cache share included, computed again with the
    plugin's own code. Those rows are marked `backfilled`.

  A user who ran the unreleased branch keeps history rows without a cache share. Those
  rows are skipped for the cache share. Until a new loop finishes, the forecast uses the API's
  default.

## What this does not show

- This is an example, not a validation: 9 small tasks in one repo on one machine.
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
