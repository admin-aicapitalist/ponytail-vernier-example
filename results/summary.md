# Forecast vs actual

USD at API list price (on a plan: what the same use would cost on the API).

| Task | Model | Loop model | Forecast (low / expected / high) | Actual | Rounds forecast | Rounds actual | Claude Code's total | Verdict |
|---|---|---|---|---|---|---|---|---|
| task-15 | haiku-5-5 | v3 | 0.005 / **0.016** / 0.084 | **0.025** | 2 (1 to 3.2) | 1 | 0.025 | inside the range; actual / expected 1.57x |
| task-16 | haiku-5-5 | v3 | 0.011 / **0.032** / 0.16 | **0.053** | 2 (1 to 3) | 3 | 0.053 | inside the range; actual / expected 1.68x |
| task-19 | sonnet-5-5 | v3 | 0.087 / **0.27** / 1.47 | **0.29** | 2 (1 to 3.4) | 2 | 0.29 | inside the range; actual / expected 1.09x |
| task-20 | sonnet-5-5 | v3 | 0.086 / **0.26** / 1.43 | **0.48** | 2 (1 to 3.3) | 3 | 0.48 | inside the range; actual / expected 1.82x |
| task-2 | sonnet-5-5 | v3 | 0.098 / **0.28** / 1.44 | **0.37** | 2 (1 to 3.2) | 2 | 0.37 | inside the range; actual / expected 1.34x |
| task-3 | sonnet-5-5 | v3 | 0.099 / **0.28** / 1.41 | **0.51** | 2 (1 to 3.1) | 3 | 0.51 | inside the range; actual / expected 1.83x |
| task-5 | sonnet-5-5 | v3 | 0.10 / **0.28** / 1.37 | **0.25** | 2 (1 to 3) | 1 | 0.25 | inside the range; actual / expected 0.90x |
| task-6 | sonnet-5-5 | v3 | 0.099 / **0.28** / 1.37 | **0.31** | 2 (1 to 3) | 2 | 0.31 | inside the range; actual / expected 1.13x |

## task-15

Write turn: forecast 0.005, actual 0.014.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 0 | 0.003 / 0.007 | 0.002 / 0.003 | 0.011 | (round 1: forecast only) |

## task-16

Write turn: forecast 0.014, actual 0.013.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 3 | 0.007 / 0.010 | 0.002 / 0.010 | 0.020 | (round 1: forecast only) |
| 2 | 1 | 0.007 / 0.008 | 0.002 / 0.006 | 0.014 | 0.031 / 0.019 |
| 3 | 0 | 0.007 / 0.005 | 0.002 / 0.002 | 0.007 | 0.045 / 0.017 ASKED |

## task-19

Write turn: forecast 0.081, actual 0.093.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.063 / 0.091 | 0.030 / 0.043 | 0.13 | (round 1: forecast only) |
| 2 | 0 | 0.063 / 0.048 | 0.030 / 0.015 | 0.063 | 0.21 / 0.12 |

## task-20

Write turn: forecast 0.079, actual 0.13.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.062 / 0.092 | 0.031 / 0.047 | 0.14 | (round 1: forecast only) |
| 2 | 1 | 0.062 / 0.067 | 0.031 / 0.042 | 0.11 | 0.26 / 0.14 |
| 3 | 0 | 0.062 / 0.076 | 0.031 / 0.025 | 0.10 | 0.36 / 0.12 ASKED |

## task-2

Write turn: forecast 0.091, actual 0.13.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.061 / 0.10 | 0.031 / 0.056 | 0.16 | (round 1: forecast only) |
| 2 | 0 | 0.061 / 0.066 | 0.031 / 0.014 | 0.080 | 0.27 / 0.14 |

## task-3

Write turn: forecast 0.094, actual 0.13.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 2 | 0.059 / 0.10 | 0.032 / 0.073 | 0.18 | (round 1: forecast only) |
| 2 | 1 | 0.059 / 0.077 | 0.032 / 0.043 | 0.12 | 0.30 / 0.18 ASKED |
| 3 | 0 | 0.059 / 0.062 | 0.032 / 0.025 | 0.087 | 0.42 / 0.15 ASKED |

## task-5

Write turn: forecast 0.097, actual 0.13.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 0 | 0.058 / 0.088 | 0.032 / 0.034 | 0.12 | (round 1: forecast only) |

## task-6

Write turn: forecast 0.095, actual 0.13.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.059 / 0.061 | 0.032 / 0.047 | 0.11 | (round 1: forecast only) |
| 2 | 0 | 0.059 / 0.059 | 0.032 / 0.021 | 0.080 | 0.22 / 0.11 |
