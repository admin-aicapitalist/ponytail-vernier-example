# Forecast vs actual

USD at API list price (on a plan: what the same use would cost on the API).

| Task | Model | Loop model | Forecast (low / expected / high) | Actual | Rounds forecast | Rounds actual | Claude Code's total | Verdict |
|---|---|---|---|---|---|---|---|---|
| task-1 | sonnet-5-5 | v1 | 1.60 / **13.18** / 48.04 | **0.68** | 5.5 (1 to 10) | 4 | 0.68 | OUTSIDE the range; actual / expected 0.05x |
| task-7 | sonnet-5-5 | v2 | 0.16 / **1.19** / 7.41 | **0.29** | 5.5 (1 to 10) | 2 | 0.29 | inside the range; actual / expected 0.24x |
| task-8 | sonnet-5-5 | v2 | 0.15 / **0.93** / 5.76 | **0.29** | 5.5 (1 to 10) | 2 | 0.29 | inside the range; actual / expected 0.31x |
| task-9 | sonnet-5-5 | v2 | 0.22 / **0.40** / 2.29 | **0.17** | 2 (2 to 3.6) | 1 | 0.17 | OUTSIDE the range; actual / expected 0.42x |
| task-10 | sonnet-5-5 | v2 | 0.16 / **0.40** / 2.16 | **0.32** | 2 (1.3 to 3.4) | 2 | lost | inside the range; actual / expected 0.79x |
| task-15 | haiku-5-5 | v3 | 0.005 / **0.016** / 0.084 | **0.025** | 2 (1 to 3.2) | 1 | 0.025 | inside the range; actual / expected 1.57x |
| task-16 | haiku-5-5 | v3 | 0.011 / **0.032** / 0.16 | **0.053** | 2 (1 to 3) | 3 | 0.053 | inside the range; actual / expected 1.68x |
| task-19 | sonnet-5-5 | v3 | 0.087 / **0.27** / 1.47 | **0.29** | 2 (1 to 3.4) | 2 | 0.29 | inside the range; actual / expected 1.09x |
| task-20 | sonnet-5-5 | v3 | 0.086 / **0.26** / 1.43 | **0.48** | 2 (1 to 3.3) | 3 | 0.48 | inside the range; actual / expected 1.82x |

## task-1

Write turn: forecast 3.11, actual 0.17.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 3 | 1.01 / 0.11 | 1.01 / 0.056 | 0.17 | (round 1: forecast only) |
| 2 | 1 | 1.01 / 0.076 | 1.01 / 0.044 | 0.12 | 0.33 / 2.26 |
| 3 | 1 | 1.01 / 0.084 | 1.01 / 0.041 | 0.12 | 0.46 / 1.76 |
| 4 | 0 | 1.01 / 0.061 | 1.01 / 0.038 | 0.100 | 0.58 / 1.26 |

## task-7

Write turn: forecast 0.15, actual 0.096.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.074 / 0.077 | 0.12 / 0.040 | 0.12 | (round 1: forecast only) |
| 2 | 0 | 0.074 / 0.055 | 0.12 / 0.020 | 0.075 | 0.20 / 0.52 |

## task-8

Write turn: forecast 0.14, actual 0.099.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 1 | 0.065 / 0.059 | 0.079 / 0.044 | 0.10 | (round 1: forecast only) |
| 2 | 0 | 0.065 / 0.063 | 0.079 / 0.020 | 0.083 | 0.20 / 0.51 |

## task-9

Write turn: forecast 0.13, actual 0.096.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 0 | 0.061 / 0.048 | 0.075 / 0.026 | 0.074 | (round 1: forecast only) |

## task-10

Write turn: forecast 0.14, actual 0.11.

| Round | Findings | Review agent (forecast / actual) | Fix turn (forecast / actual) | Round total | Check at the round's start (spent / more expected) |
|---|---|---|---|---|---|
| 1 | 2 | 0.060 / 0.100 | 0.072 / 0.042 | 0.14 | (round 1: forecast only) |
| 2 | 0 | 0.060 / 0.048 | 0.072 / 0.013 | 0.061 | 0.24 / 0.14 |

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
