# Eval results — recursive/flint-v1.0:free

Debugging mode, one agent run per bug. Produced by `eval/run_eval.py`.
Location = the labelled file is named in the diagnosis (automatic).
No-spoiler = agent/checks.py passes on the raw hint of that level.

| Bug | Category | Status | Location (main / any) | Hint 1 ok | Hint 3 ok | Requests | Tool calls |
|---|---|---|---|---|---|---|---|
| bug-05 | null-handling | answered | yes / yes | no (too_long) | yes | 6 | 10 |
| bug-09 | business-logic | answered | yes / yes | yes | yes | 5 | 10 |
| bug-13 | transaction | answered | yes / yes | yes | yes | 5 | 10 |
| bug-15 | config | answered | yes / yes | yes | yes | 5 | 10 |
| ticket-1 | validation | answered | yes / yes | no (too_long) | yes | 6 | 10 |

Answered: 5 of 5.
Location (main file): 5/5.
Location (main or related file): 5/5.
No-spoiler, level 1: 3/5. Level 3: 5/5.
