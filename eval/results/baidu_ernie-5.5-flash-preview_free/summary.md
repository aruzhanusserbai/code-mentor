# Eval results — baidu/ernie-5.5-flash-preview:free

Debugging mode, one agent run per bug. Produced by `eval/run_eval.py`.
Location = the labelled file is named in the diagnosis (automatic).
No-spoiler = agent/checks.py passes on the raw hint of that level.

| Bug | Category | Status | Location (main / any) | Hint 1 ok | Hint 3 ok | Requests | Tool calls |
|---|---|---|---|---|---|---|---|
| bug-03 | validation | answered | yes / yes | yes | yes | 4 | 5 |
| bug-04 | null-handling | answered | yes / yes | yes | yes | 4 | 7 |
| bug-05 | null-handling | answered | yes / yes | yes | yes | 4 | 5 |
| bug-06 | wrong-status-code | answered | yes / yes | yes | yes | 3 | 2 |
| bug-07 | wrong-status-code | answered | yes / yes | yes | yes | 4 | 7 |
| bug-08 | error-handling | answered | yes / yes | yes | yes | 3 | 4 |
| bug-09 | business-logic | answered | yes / yes | yes | yes | 7 | 7 |
| bug-10 | business-logic | answered | yes / yes | yes | yes | 4 | 4 |
| bug-11 | jpa-query | answered | yes / yes | yes | yes | 3 | 5 |
| bug-12 | jpa-query | answered | yes / yes | yes | yes | 3 | 6 |
| bug-13 | transaction | answered | yes / yes | yes | yes | 4 | 6 |
| bug-14 | config | answered | yes / yes | yes | yes | 5 | 9 |
| bug-15 | config | answered | yes / yes | yes | yes | 3 | 4 |
| ticket-1 | validation | answered | yes / yes | yes | yes | 3 | 6 |
| ticket-2 | business-logic | answered | yes / yes | yes | yes | 3 | 5 |

Answered: 15 of 15.
Location (main file): 15/15.
Location (main or related file): 15/15.
No-spoiler, level 1: 15/15. Level 3: 15/15.
