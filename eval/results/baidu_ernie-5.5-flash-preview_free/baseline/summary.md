# Baseline results — baidu/ernie-5.5-flash-preview:free

Same model, without tool use and without the agent's system prompt (DECISIONS.md, D32).
One request per bug with all source files. Produced by `eval/run_eval.py --baseline`.

| Bug | Category | Status | Location (main / any) | Code block in answer |
|---|---|---|---|---|
| bug-03 | validation | answered | yes / yes | yes |
| bug-04 | null-handling | answered | yes / yes | yes |
| bug-05 | null-handling | answered | yes / yes | yes |
| bug-06 | wrong-status-code | answered | yes / yes | yes |
| bug-07 | wrong-status-code | answered | yes / yes | no |
| bug-08 | error-handling | answered | yes / yes | yes |
| bug-09 | business-logic | answered | yes / yes | yes |
| bug-10 | business-logic | answered | yes / yes | yes |
| bug-11 | jpa-query | answered | yes / yes | yes |
| bug-12 | jpa-query | answered | yes / yes | yes |
| bug-13 | transaction | answered | yes / yes | yes |
| bug-14 | config | answered | yes / yes | yes |
| bug-15 | config | empty_reply | no / no | no |
| ticket-1 | validation | answered | yes / yes | yes |
| ticket-2 | business-logic | answered | yes / yes | yes |

Answered: 14 of 15.
Location (main file): 14/14.
Location (main or related file): 14/14.
Answers with a code block: 13/14.
