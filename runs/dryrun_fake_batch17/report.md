# Batch report: _dryrun_fake_batch

SELF-ANNOTATED references (not official BIRD GT). Per-sample rows: per_sample.csv

| metric | baseline | planpool |
|---|---|---|
| n | 17 | 17 |
| success rate | 0.000 (0) | 0.000 (0) |
| mean questions to user | 0.00 | 0.00 |
| mean ambiguity recall (encoder proxy) | 0.000 | 0.000 |
| mean turns | 6.4 | 7.4 |
| mean budget used | 19.2 | 19.2 |
| forced submits | 17 | 17 |
| format errors (total) | 0 | 0 |
| tokens agent in/out | 1090/545 | 1260/630 |
| tokens user-sim in/out | 0/0 | 0/0 |
| est. cost USD (list price) | 0.0002 | 0.0002 |
| wall clock | wall_clock_seconds=7 | wall_clock_seconds=7 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 17/0/0/0/0 |
| LEAKS (must be 0) | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=17
- planpool: wrong_result_budget_exhausted=17

## Paired outcomes (baseline vs planpool, n=17)

- both succeed: 0 []
- only baseline: 0 []
- only planpool: 0 []
- both fail: 17 ['alien_1', 'alien_2', 'alien_8', 'archeology_3', 'credit_1', 'credit_3', 'credit_4', 'cross_db_1', 'cross_db_2', 'cross_db_3', 'crypto_1', 'crypto_5', 'cybermarket_1', 'disaster_1', 'disaster_2', 'polar_7', 'virtual_1']
