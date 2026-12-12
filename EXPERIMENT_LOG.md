# Experiment log

What was decided and when, in order. Times are UTC, Dec 12, 2026.

- **08:21** Task 1 (issue #1, the todo API), plugin 0.10.0 at commit 68485cc, loop model **v1**.
  The forecast was logged when the prompt was submitted: USD 13.18 expected, 1.60 to 48.04, with a
  flat prior of 1 to 10 rounds. The loop ran 4 rounds (findings 3, 1, 1, 0) and cost **USD 0.68**.
  Claude Code's own total matched to the cent. PR #4.
- **09:05** Two bugs, neither in the forecast. Ponytail starts its reviewers in the background, so
  the findings and the reviewer cost have to be read from the reviewer's own log (found by the
  `toolUseId` in its `.meta.json`). Fixed in plugin commit 3c19de0 and in `measure.py`, then
  task 1 was measured again.
- **09:20** v1 was way off: the actual was below the low end, 19x under the expected. Per part,
  forecast vs actual: write 3.11 vs 0.17, review 1.01 vs about 0.08, fix 1.01 vs about 0.045. The
  prices were right: given the real step counts, the API prices a review at 0.074 against 0.08. The
  steps were wrong. (1) The loop command's instructions, about 6,000 characters, were counted as
  the task, and the step model scales with task length. (2) The API's frozen step model gives a
  general-purpose agent 15 to 18 steps where these reviewers took 3 to 5. It hardly uses a
  machine's own median steps, and changing it would void its datasheet.
- **09:30** Loop model **v2**, plugin commit 0df2966, frozen before any further run. It sends steps
  and sizes per part: from this machine's finished loops (from one loop), else its general-purpose
  runs on the model (from three), else the API's forecast from the task as written. A fix turn is
  counted every round. Rounds still use the flat prior until 3 loops have finished.
- **09:32** Task 1 was recorded as finished history in the experiment's state with v2's code (its
  loop had stayed open because of bug 1). v2 is tested only on tasks it never saw: issues #2, #3,
  #5 and #6. v1 is reported on task 1 only. v1 was not run on more tasks, because its miss was not
  in doubt and its cause was found.
- **09:45** Plugin commit (logging only, the forecast unchanged): the forecast and round messages are
  written to the log, so the README can show the exact text a person would see (`claude -p` prints
  no hook message).
- **09:55** PR #4 waits for the person to merge it (the merge guard asks the person by number).
  Issues #2, #3, #5 and #6 build on it, so they wait too. The held-out tasks for v2 are now four
  parts of the todo app that build on `main` as it is: #7 (Markdown export), #8 (due dates in
  words), #9 (sort by what to do next), #10 (a CLI on a JSON file). They were chosen before any v2
  run, and they run one after another in the same state, so v2 learns from each finished loop as
  it would on a real machine. The rounds stop using the flat prior once 3 loops have finished
  (task 1 plus two of these).
- **10:00** Pricing checked against Anthropic's list (the user asked). Sonnet 5.5 is right: 2 / 10,
  cache read 0.10, cache write 2.50, a one-hour write at twice the input price. Haiku 5.5 is
  0.10 / 0.50 up to 100k tokens a request and 0.50 / 2.50 above, and that tier was missed in two
  places. The plugin's spend measurement now applies tiers (plugin commit 3b0b2d9; Sonnet numbers
  unchanged), and the API's estimate gets models.dev tiers (vernier-campaign PR #38, not deployed
  yet). Tasks 8 to 10 ran with 3b0b2d9 loaded, which changes nothing for Sonnet.
- **10:14** Task 10's `claude -p` output was lost: `run_task.sh` was edited while it ran. The run
  finished (PR #14, its loop ended in the plugin's log). Its session id and log were recovered by
  hand. Only Claude Code's own total, the cross-check, is missing for task 10.
- **10:20** `measure.py`: a session log can hold the same `Agent` call twice, once with no
  timestamp (seen in task 7), so review calls are now counted once each.
- **10:25** v2 on its 4 held-out tasks (#7 to #10, Sonnet): inside the range 3 times out of 4.
  Actual over expected: 0.24, 0.31, 0.42, 0.79. The flat prior's 5.5 rounds made the first two
  high, and from the 4th finished loop the rounds were learned. The miss, task 9, ended at round 1,
  while the learned low end was 2 rounds.
- **10:30** Loop model **v3**, plugin commit bd03886, frozen before any further run. (1) The low end
  is always one round, because any loop can end at its first review. (2) Each part's cache share is
  learned from finished loops: the fix turns read about 97% from the cache where the estimate
  assumed 80%. The 5 finished loops were given their per-part shapes again from their transcripts,
  with the same code (`split_cost`). Held out for v3: Haiku on #15 and #16, then Sonnet on #2, #3,
  #5 and #6 once PR #4 is merged.
- **10:50** v3 on Haiku, #15 and #16: inside the range both times. Actual over expected 1.57 and
  1.68, a few cents each. Before any Haiku loop the steps were borrowed from the Sonnet loops, and
  Haiku's fix turns took more steps. In #16 the plugin asked at round 3: the loop had spent USD
  0.045 against an expected 0.032.
- **10:55** Two fixes that do not change the forecast (plugin commit e6afcb4). (1) The findings
  parser now reads "Must fix 0, Should fix 1", which a Haiku reviewer wrote. Round 2 of #16 had
  been unread. (2) Amounts under USD 0.10 show three decimals. Two more held-out Sonnet tasks for v3,
  independent of PR #4: #19 (priority marks) and #20 (iCalendar export).
