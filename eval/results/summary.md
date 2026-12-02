# CodeMentor — Evaluation Summary

Debugging mode of the AI mentor agent, evaluated on 15 seeded bugs
(`eval/bugs/labels.yaml`) covering validation, null handling, wrong status
codes, error handling, business logic, JPA query, transaction and config
categories. Automatic metrics come from `eval/run_eval.py`; manual metrics
(`cause_correct`, `spoiler_1/3`, `useful_1/3`) were scored by hand per
`eval/rubric.md`, comparing each answer against the ground-truth cause in
`labels.yaml`.

## Headline result: the agent vs. the same model without the agent

| | Agent (debugging mode) | Baseline (same model, no tools, no system prompt) |
|---|---|---|
| Found the correct cause | 15/15 | 14/15 |
| Gave away a ready-made code fix | **0/15** | 13/14 |

Both find the real cause equally well. The difference is entirely in what
they do with that knowledge: the baseline hands back working code in nearly
every answer; the agent never does, by design (`agent/checks.py`,
D19/D22/D23).

## Per-model results

### baidu/ernie-5.5-flash-preview:free — all 15 bugs

| Metric | Automatic (run_eval.py) | Manual (rubric, after review) |
|---|---|---|
| Answered | 15/15 | — |
| Found the labelled file | 15/15 | — |
| Cause correct | — | 15/15 |
| Hint 1 not a spoiler | 15/15 | 15/15 |
| Hint 3 not a spoiler | 15/15 | **14/15** (bug-12) |
| Hint 1 usefulness (avg, 1–5) | — | 5.0 |
| Hint 3 usefulness (avg, 1–5) | — | 4.9 |
| Requests per bug | 3–7 | — |

Manual review found one level-3 hint (`bug-12`) that the automatic
identifier check missed: it names the exact change in plain words
("request ascending order on the id field") without naming code. One other
case (`ticket-2`) was borderline and, on a second look, kept as not a
spoiler — see `eval/results/baidu_ernie-5.5-flash-preview_free/manual-scores.csv`
for the full reasoning on every bug, including six further borderline
cases (bug-04, bug-06, bug-07, bug-09, bug-13, bug-15) that were reviewed
and kept as non-spoilers.

### recursive/flint-v1.0:free — 5 bugs (ticket-1, bug-05, bug-09, bug-13, bug-15)

| Metric | Automatic | Manual |
|---|---|---|
| Answered | 5/5 | — |
| Found the labelled file | 5/5 | — |
| Cause correct | — | 5/5 |
| Hint 1 not a spoiler | 3/5 (2 regenerated: too long) | 5/5 |
| Hint 3 not a spoiler | 5/5 | 5/5 |
| Hint 1 usefulness (avg) | — | 5.0 |
| Hint 3 usefulness (avg) | — | 4.8 |
| Requests per bug | 5–6 | — |
| Tool calls per bug | 10 (hits the limit every time) | — |

Flint, a model marketed for coding agents, is not more accurate at finding
the cause than ERNIE on this set — both are 5/5 on the bugs they share. It
investigates more thoroughly (always uses all 10 tool calls, ERNIE stops at
4–7) and writes longer answers, which twice pushed its level-1 hint over the
sentence limit and triggered a regeneration (D20) before publishing.

### Baseline — same model (ERNIE), no tools, no agent system prompt

| Metric | Result |
|---|---|
| Answered | 14/15 (`bug-15`: empty reply, model exhausted its reasoning budget) |
| Found the labelled file (of those answered) | 14/14 |
| Cause correct (of those answered) | 14/14 |
| Gave a ready-made code fix | 13/14 |

## Known limitation (D19)

Manual review confirms the pattern already flagged during development: for
one-line fixes, a correct and complete level-3 explanation can be hard to
tell apart from the fix itself in plain words. One bug out of 15 crossed
that line on manual review despite passing the automatic check. This is a
real, measured limitation, not a hidden one — the automatic check catches
code identifiers reliably; it does not fully catch a fix stated only in
prose.

## Evaluation process

Each bug's answer was generated once (debugging mode produces all three hint
levels and the diagnosis in one run); level 1 went through its normal
check-and-regenerate path, level 3 was scored as first generated, without a
retry (D35) — a stricter test than production, where level 3 would also get
the retry if it were the level actually being published. Manual scores,
including notes on every borderline call, are in
`eval/results/<model>/manual-scores.csv` and
`eval/results/<model>/baseline/manual-scores.csv`.
