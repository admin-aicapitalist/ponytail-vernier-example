# Forecast vs actual

USD at API list price (on a plan: what the same use would cost on the API).

| Task | Forecast (low / expected / high) | Actual | Rounds forecast | Rounds actual | Claude Code's total | Verdict |
|---|---|---|---|---|---|---|
| task-1 | 1.60 / **13.18** / 48.04 | **0.68** | 5.5 (1 to 10) | 4 | 0.68 | OUTSIDE the range; actual / expected 0.05x |

## task-1

Write turn: forecast 3.11, actual 0.17.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 3 | 1.01 / 0.11 | 1.01 / 0.06 | 0.17 | (round 1: forecast only) |
| 2 | 1 | 1.01 / 0.08 | 1.01 / 0.04 | 0.12 | 0.33 / 2.26 |
| 3 | 1 | 1.01 / 0.08 | 1.01 / 0.04 | 0.12 | 0.46 / 1.76 |
| 4 | 0 | 1.01 / 0.06 | 1.01 / 0.04 | 0.10 | 0.58 / 1.26 |
