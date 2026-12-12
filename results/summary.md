# Forecast vs actual

USD at API list price (on a plan: what the same use would cost on the API).

| Task | Loop model | Forecast (low / expected / high) | Actual | Rounds forecast | Rounds actual | Claude Code's total | Verdict |
|---|---|---|---|---|---|---|---|
| task-1 | v1 | 1.60 / **13.18** / 48.04 | **0.68** | 5.5 (1 to 10) | 4 | 0.68 | OUTSIDE the range; actual / expected 0.05x |
| task-7 | v2 | 0.16 / **1.19** / 7.41 | **0.29** | 5.5 (1 to 10) | 2 | 0.29 | inside the range; actual / expected 0.24x |
| task-8 | v2 | 0.15 / **0.93** / 5.76 | **0.29** | 5.5 (1 to 10) | 2 | 0.29 | inside the range; actual / expected 0.31x |
| task-9 | v2 | 0.22 / **0.40** / 2.29 | **0.17** | 2 (2 to 3.6) | 1 | 0.17 | OUTSIDE the range; actual / expected 0.42x |
| task-10 | v2 | 0.16 / **0.40** / 2.16 | **0.32** | 2 (1.3 to 3.4) | 2 | 0.00 | inside the range; actual / expected 0.79x |

## task-1

Write turn: forecast 3.11, actual 0.17.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 3 | 1.01 / 0.11 | 1.01 / 0.06 | 0.17 | (round 1: forecast only) |
| 2 | 1 | 1.01 / 0.08 | 1.01 / 0.04 | 0.12 | 0.33 / 2.26 |
| 3 | 1 | 1.01 / 0.08 | 1.01 / 0.04 | 0.12 | 0.46 / 1.76 |
| 4 | 0 | 1.01 / 0.06 | 1.01 / 0.04 | 0.10 | 0.58 / 1.26 |

## task-7

Write turn: forecast 0.15, actual 0.10.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.07 / 0.08 | 0.12 / 0.04 | 0.12 | (round 1: forecast only) |
| 2 | 0 | 0.07 / 0.05 | 0.12 / 0.02 | 0.08 | 0.20 / 0.52 |

## task-8

Write turn: forecast 0.14, actual 0.10.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.07 / 0.06 | 0.08 / 0.04 | 0.10 | (round 1: forecast only) |
| 2 | 0 | 0.07 / 0.06 | 0.08 / 0.02 | 0.08 | 0.20 / 0.51 |

## task-9

Write turn: forecast 0.13, actual 0.10.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 0 | 0.06 / 0.05 | 0.07 / 0.03 | 0.07 | (round 1: forecast only) |

## task-10

Write turn: forecast 0.14, actual 0.11.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 2 | 0.06 / 0.10 | 0.07 / 0.04 | 0.14 | (round 1: forecast only) |
| 2 | 0 | 0.06 / 0.05 | 0.07 / 0.01 | 0.06 | 0.24 / 0.14 |
