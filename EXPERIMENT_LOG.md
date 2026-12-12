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
