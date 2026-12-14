# Ponytail x Vernier: what a review loop will cost, before it runs

[Ponytail](https://github.com/DietrichGebert/ponytail)'s `/ponytail-task-to-pr` turns a ticket into
a reviewed pull request. It writes the code and opens the PR. Then a review agent reads the PR, the
main agent fixes what it found, and this repeats until a reviewer finds nothing (up to 10 rounds).
It runs unattended, so you see the cost only afterwards.

The [Vernier plugin for Claude Code](https://github.com/admin-aicapitalist/claude-code-vernier)
forecasts the cost of the whole loop before it starts, and again at every round. In this
repo, Ponytail built a small todo app from the issues, and every forecast is compared with what
the loop really cost.

## What you see

Before Ponytail writes any code:

```
Vernier forecast: review loop (ponytail-task-to-pr) on claude-sonnet-5-5: the whole loop should
cost about 0.2% of your five-hour window, about USD 0.26 at list price. It writes the code, then runs
about 2 review rounds (as your last 8 review loops on this machine needed); each round is a review
agent (about USD 0.062) and a fix (about USD 0.031).
```

At each later round, it says what is spent and what is left. When the loop has gone past its
forecast, it asks before the next round starts:

```
Vernier forecast: review loop round 3: USD 0.36 spent so far (0.2% of the window), against a
forecast of about USD 0.26 for the whole loop. About USD 0.12 more expected (1 more round(s) at
about USD 0.12 each). Findings by round: 1, 1. The loop is over its forecast.
```

These are the messages from task #20 below. Plugin 0.10.1 ran them and started each with
"Vernier spend check"; from 0.13.0 they start with "Vernier forecast", the rest is the same.

## Use it

In Claude Code, install both plugins:

```
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
/plugin marketplace add admin-aicapitalist/claude-code-vernier
/plugin install vernier@vernier        (paste a free key from https://api.aicapitalist.net/signup)
```

Then run a task as usual: `/ponytail-task-to-pr https://github.com/you/repo/issues/12`.

The plugin keeps a record of your finished loops on your machine: how many rounds they took and
how big each step was. Each new forecast is built from that record, so it gets closer to how your
tasks really run. The Vernier API turns those sizes into prices.

## Forecast vs actual

USD at API list price, one row per Ponytail task.

| Task | Model | Expected | Actual | Actual / expected | Rounds expected | Rounds actual |
|---|---|---|---|---|---|---|
| [#15](../../issues/15) search | Haiku 5.5 | 0.016 | 0.025 | 1.57 | 2 | 1 |
| [#16](../../issues/16) repeating todos | Haiku 5.5 | 0.032 | 0.053 | 1.68 | 2 | 3 |
| [#19](../../issues/19) priority marks | Sonnet 5.5 | 0.27 | 0.29 | 1.09 | 2 | 2 |
| [#20](../../issues/20) iCalendar export | Sonnet 5.5 | 0.26 | 0.48 | 1.82 | 2 | 3 |
| [#2](../../issues/2) due dates, overdue filter | Sonnet 5.5 | 0.28 | 0.37 | 1.34 | 2 | 2 |
| [#3](../../issues/3) SQLite storage | Sonnet 5.5 | 0.28 | 0.51 | 1.83 | 2 | 3 |
| [#5](../../issues/5) edit a title | Sonnet 5.5 | 0.28 | 0.25 | 0.90 | 2 | 1 |
| [#6](../../issues/6) /stats | Sonnet 5.5 | 0.28 | 0.31 | 1.13 | 2 | 2 |

Every task came in within 2x of its forecast, and most a little above it. Most of the gap is the
number of rounds: tasks that needed a third round cost 1.7x to 1.8x the forecast.

Per round detail: [results/summary.md](results/summary.md). How the forecast was built and tested:
[EXPERIMENT_LOG.md](EXPERIMENT_LOG.md).
