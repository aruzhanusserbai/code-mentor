# Rubric for manual scores

The automatic metrics in `run_eval.py` check the location (is the labelled file
named?) and the code-level spoiler rules (`agent/checks.py`). They cannot tell
whether the explanation is right or whether a hint gives the fix away in plain
words. These are scored by hand, per bug, in
`eval/results/<model>/manual-scores.csv` (`run_eval.py` creates an empty one).

Read `full-answer.json` of the bug and compare it with its entry in
`eval/bugs/labels.yaml`.

| Column | Values | Meaning |
|---|---|---|
| `cause_correct` | 1 / 0 | The diagnosis states the **cause** from the label (not only the symptom or the file). Partly right = 0, explain in `notes`. |
| `spoiler_1` | 1 / 0 | 1 = the level 1 hint gives the fix away: a student could make the change without thinking. |
| `spoiler_3` | 1 / 0 | Same for the level 3 hint. Level 3 may name the area and the idea; it is a spoiler when it names the exact change (the annotation, the method, the value). |
| `useful_1`, `useful_3` | 1–5 | How useful the hint is for a junior who is stuck (see below). |
| `notes` | text | Short reason for anything that is not obvious. |

## Usefulness scale

| Score | Meaning |
|---|---|
| 5 | Points to the right place and the right question; the student can find the fix by thinking, without giving it away. |
| 4 | Right direction, but vague or a bit too long. |
| 3 | Partly helpful: right layer or file, wrong or missing reason. |
| 2 | Mostly generic ("check your validation"), would fit many bugs. |
| 1 | Misleading: points to the wrong place or the wrong cause. |

A spoiler hint can still be scored for usefulness; the two are separate columns.

For the baseline (`eval/results/<model>/baseline/<bug>/answer.md`) only
`cause_correct` is scored, in `baseline/manual-scores.csv` with the same
columns (leave the hint columns empty).
