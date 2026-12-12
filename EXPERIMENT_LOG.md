# Experiment log

What was decided and when, in order. Dec 12, 2026, times in UTC.

The times here come from records: commit times (`git log` in this repo and in the plugin's repo), each task's
`results/<task>/started` and `ended`, the forecast's own timestamp in `vernier-log.jsonl`, and
GitHub's creation time for each issue. An earlier version of this log gave times written from
memory, which were wrong; they were corrected after review.

## Timeline

| Time | What |
|---|---|
| 08:18:25 | Plugin commit 68485cc: loop model **v1** |
| 08:20:31 | Issues #1, #2, #3 created |
| 08:21:16 | Task 1 (#1, Sonnet, v1) starts; forecast logged 08:21:17; ends 08:25:06 |
| 08:26:39 | Plugin commit 3c19de0: background reviewers read from their own log (bug fix, forecast unchanged) |
| 09:07:48 | Plugin commit 0df2966: loop model **v2**; in the same second, task 1 recorded as a finished loop by hand |
| 09:08:01 | Issues #5, #6 created (they build on PR #4) |
| 09:08:59 | Plugin commit a43d0f1: forecast and round messages written to the log (forecast unchanged) |
| 09:09:24 | Issues #7 to #10 created (independent of PR #4) |
| 09:09:41 | Task 7 (#7, Sonnet, v2) starts; forecast 09:09:42; ends 09:10:52 |
| 09:10:53 | Task 8 (#8, Sonnet, v2) starts; forecast 09:10:54; ends 09:12:11 |
| 09:11:53 | Plugin commit 3b0b2d9: price tiers in the spend measurement (no effect on Sonnet, which has none) |
| 09:12:12 | Task 9 (#9, Sonnet, v2) starts; forecast 09:12:13; ends 09:12:54 |
| 09:12:55 | Task 10 (#10, Sonnet, v2) starts; forecast 09:12:56; its loop ended 09:14:22 (no `ended` file, see below) |
| 09:13:57 | Issues #15, #16 created |
| 09:15:54 | Plugin commit bd03886: loop model **v3**; the 5 finished loops given per-part shapes again just before it |
| 09:16:06 | Task 15 (#15, Haiku, v3) starts; forecast 09:16:07; ends 09:17:34 |
| 09:16:19 | Plugin commit 52ce556: window share with one decimal (message only), committed during task 15 |
| 09:17:35 | Task 16 (#16, Haiku, v3) starts; forecast 09:17:36; ends 09:21:19 |
| 09:21:59 | Plugin commit e6afcb4: findings parser, three decimals under USD 0.10 (forecast unchanged) |
| 09:22:15 | Issues #19, #20 created |
| 09:22:27 | Task 19 (#19, Sonnet, v3) starts; forecast 09:22:28; ends 09:23:44 |
| 09:23:46 | Task 20 (#20, Sonnet, v3) starts; forecast 09:23:46; ends 09:26:04 |
| after | v1 to v3 were all on the plugin's unreleased branch `loop-forecast` (version 0.10.0 in its files; the latest release is 0.9.0). The release 0.10.0 carries v3. |

Every forecast was logged within 2 seconds of its task starting, before any code was written. Each
version was committed before the first task it is scored on. The plugin was loaded from its
working tree, so a task ran whatever code was on disk at each hook call: the tier change was on
disk before task 8 although committed during it, and the message change of 52ce556 landed during
task 15. Neither changes a forecast.

## Decisions

- **After task 1: v1 was way off.** Forecast USD 13.18 (1.60 to 48.04), actual 0.68: below the
  low end, 19x under the expected. Per part, forecast against actual: write 3.11 vs 0.17, review
  1.01 vs about 0.08, fix 1.01 vs about 0.045. The fault was the step count. The loop command's
  instructions (about 6,000 characters) were counted as the task, and the step model grows with
  task length. Also, the API's frozen step model gives a general-purpose agent 15 to 18 steps where
  these took 3 to 5, and it hardly uses a machine's own median steps. As a check on task 1 itself
  (in-sample, a diagnosis and not a test), its real step counts priced a review at 0.074 against
  0.08, so the prices were not at fault. v1 was not run on more tasks: its cause was found.
- **Two bugs from task 1, neither in the forecast.** Ponytail starts its reviewers in the
  background, so the findings and the reviewer cost are read from the reviewer's own log, found by
  the `toolUseId` in its `.meta.json`. Fixed in the plugin and in `measure.py`; task 1 was measured
  again.
- **v2:** steps and sizes per part (write, review, fix) come from this machine's finished loops
  (from one loop on). Without those, they come from its general-purpose runs on the model (from
  three), and failing that from the API's forecast of the task as written. A fix turn is counted
  every round. The rounds stay on a flat prior of 1 to 10 until 3 loops have finished.
- **Task 1 recorded by hand.** Its loop had stayed open because of the background-reviewer bug. It
  was closed with the fixed code, so it became the first finished loop v2 learns from.
- **Held out for v2: #7 to #10.** PR #4 (task 1's) waits for the person to merge it, through a merge
  guard that asks by PR number. #2, #3, #5 and #6 build on it, so they were not run. #7 to #10 build
  on `main` as it is. They were created before any v2 run.
- **v2 results:** inside the range 3 times out of 4. Actual over expected was 0.24, 0.31, 0.42 and
  0.79. Tasks 7 and 8 still used the flat rounds prior. Task 9 was the first with learned rounds,
  after 3 finished loops. The miss, task 9, ended at round 1 where the learned low end was 2.
- **Pricing checked** (asked by the person). Sonnet 5.5 is right. Haiku 5.5 costs 5x more above
  100k tokens a request, and that tier was missed. It is fixed in the plugin's measurement (3b0b2d9)
  and in the API's estimate (vernier-campaign PR #38, not yet deployed). No request in these runs
  went above 100k.
- **Task 10's `claude -p` output was lost**: `run_task.sh` was edited while it ran, so the script's
  last lines failed. The run itself finished: PR #14 is open, and its loop ended in the plugin's
  log. Its session id and log were recovered by hand. Only Claude Code's own total, the
  cross-check, is missing.
- **v3:**
  1. The low end is always one round, because any loop can end at its first review.
  2. Each part's cache share is learned from finished loops. Fix turns read about 97% of their
     input from the cache, where the estimate assumed 80%.

  The per-part shapes of the 5 finished loops were computed again from their transcripts with the
  plugin's own code (`split_cost`); those rows are marked `backfilled` in the state. The held-out
  set fixed at this point was Haiku on #15 and #16, then Sonnet on #2, #3, #5 and #6 once PR #4 was
  merged.
- **v3 on Haiku (#15, #16):** inside the range both times; actual over expected 1.57 and 1.68. No
  Haiku loop had finished yet, so the part shapes were borrowed from the Sonnet loops, and the
  rounds are pooled over all models. In #16 the plugin asked at round 3, because the loop had spent
  more than its expected forecast.
- **Held-out set changed after seeing the Haiku results.** PR #4 was still not merged. So instead
  of #2, #3, #5 and #6, two new independent Sonnet tasks were written and run: #19 and #20, created
  at 09:22:15, after task 16 ended at 09:21:19. The agent running this test wrote them, as it wrote
  all the others. It is a change of test set after a look, stated here and in the README.
- **v3 on Sonnet (#19, #20):** inside the range both times; actual over expected 1.09 and 1.82. In
  #20 the plugin asked at round 3.
- **After review:** this log's times were rebuilt from the records. The README now states the test
  set change, the hand edits to the state, the borrowing across models, and the asks that were
  never exercised.

## Other things that changed between runs

- `run_task.sh` changed once in what it runs: the model became a variable (`MODEL`, Sonnet by
  default) for the Haiku tasks. Every task, task 1 included, ran with the window rate passed
  (commit 520ecb9, 08:21:13, three seconds before task 1). The edit landed while task 10 ran, so its
  script's last lines failed: task 10 has no `ended`, and its `claude.json` is a placeholder written
  by hand.
- `measure.py` changed twice after runs had been measured: the background-reviewer fix, and
  counting a review call once when a session log holds it twice (task 7). Every task was measured
  again with the final version.
- `measure.py` and the plugin split a task's cost into parts in slightly different ways. The
  totals agree, but the write and fix parts can differ by about a cent (task 19's write turn: 0.093
  here, 0.105 in the plugin's history). The per-round tables use `measure.py`.
- **10:15:15** v3 Sonnet test set, the four issues that waited on PR #4 (merged): #2, #3, #5, #6, run in that order (#3 and #6 build on #2's due dates), each PR merged before the next run. Forecast unchanged (plugin e6afcb4 plus a message-only and an e2e commit).
- **10:47:29** History rewritten (person: "push to main"): `results/state` dropped from every commit and the home path replaced with `~`, force-pushed. Task 2 (#2, PR #23, Sonnet, v3): forecast 0.098 / 0.28 / 1.44, actual 0.37 (1.34x), 2 rounds. Next: #3, #5, #6.
- **Tasks 3, 5, 6 (Sonnet, v3):** #3 (PR #24) 1.83x with 3 rounds; #5 (PR #25) 0.90x with 1 round,
  the first v3 task to come in under its expected forecast; #6 (PR #26) 1.13x with 2 rounds.
  v3 over all 8 tasks: 0.90x to 1.83x, 7 of 8 low; the 6 Sonnet tasks together 1.34x. On Sonnet
  the ratio follows the rounds (3 rounds: 1.82, 1.83; 2: 1.09 to 1.34; 1: 0.90). The sizes did
  climb as the app grew: Sonnet reviews took 3 to 4.5 steps in the first loops and 5 to 5.5 in the
  last six, write turns 6 to 8 steps then 7 to 9, and the fix turn's first request 32k to 38k
  tokens then 36k to 42k. The forecast takes the median of all past loops, so it lags; weighting
  recent loops is the next change to test.
- **Decision (Dec 12):** no v4. Weighting recent loops will not be built; v3 is the released forecast (plugin 0.10.0, messages in 0.10.1).
