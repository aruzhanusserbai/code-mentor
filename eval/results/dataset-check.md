# Dataset check — 2026-11-30

Produced by `eval/check_dataset.py --repeat 3`.

## Patches apply

- reference: ok
- ticket-1: ok
- ticket-2: ok
- bug-03: ok
- bug-04: ok
- bug-05: ok
- bug-06: ok
- bug-07: ok
- bug-08: ok
- bug-09: ok
- bug-10: ok
- bug-11: ok
- bug-12: ok
- bug-13: ok
- bug-14: ok
- bug-15: ok

## Tests

| Variant | Expected | OK | Healthy | Notes |
|---|---|---|---|---|
| reference | all suites pass | yes | yes |  |
| ticket-1 | own suite fails | yes | yes |  |
| ticket-2 | own suite fails | yes | yes |  |
| bug-03 | own suite fails | yes | yes | also fails: ticket_4 |
| bug-04 | own suite fails | yes | yes |  |
| bug-05 | own suite fails | yes | yes |  |
| bug-06 | own suite fails | yes | yes | also fails: ticket_1, ticket_2, ticket_9, ticket_11, ticket_12, ticket_14 |
| bug-07 | own suite fails | yes | yes | also fails: ticket_13 |
| bug-08 | own suite fails | yes | yes |  |
| bug-09 | own suite fails | yes | yes | also fails: ticket_2, ticket_11, ticket_14 |
| bug-10 | own suite fails | yes | yes |  |
| bug-11 | own suite fails | yes | yes |  |
| bug-12 | own suite fails | yes | yes |  |
| bug-13 | own suite fails | yes | yes |  |
| bug-14 | own suite fails | yes | yes | also fails: ticket_1, ticket_2, ticket_6, ticket_9, ticket_11, ticket_12 |
| bug-15 | own suite fails | yes | no | service did not become healthy |
