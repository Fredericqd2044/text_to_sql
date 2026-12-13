# dev80_hfx1 vs dev80_v1 (n=80 dev tasks)

## Execution accuracy

| method | dev80_v1 | dev80_hfx1 | change | only dev80_hfx1 | only dev80_v1 | McNemar p | paired bootstrap 95% CI |
|---|---|---|---|---|---|---|---|
| baseline | 6/80 = 7.5% [3%–15%] | 10/80 = 12.5% [7%–22%] | +5.0 pp | 6 | 2 | 0.289 | [-1.2, +12.5] pp |
| planpool | 4/80 = 5.0% [2%–12%] | 11/80 = 13.8% [8%–23%] | +8.8 pp | 7 | 0 | 0.016 | [+3.8, +15.0] pp |
| planpool_v1 | 9/80 = 11.2% [6%–20%] | 11/80 = 13.8% [8%–23%] | +2.5 pp | 5 | 3 | 0.727 | [-3.8, +10.0] pp |

## Between methods within dev80_hfx1

| A vs B | A only | B only | diff | McNemar p |
|---|---|---|---|---|
| planpool vs baseline | 5 | 4 | +1.2 pp | 1.000 |
| planpool_v1 vs baseline | 5 | 4 | +1.2 pp | 1.000 |
| planpool_v1 vs planpool | 5 | 5 | +0.0 pp | 1.000 |

## Correct questions

- **baseline** (dev80_hfx1, 10): alien_8, archeology_6, crypto_4, crypto_5, crypto_9, disaster_1, insider_6, museum_6, vaccine_5, vaccine_6
  - newly correct: alien_8, archeology_6, crypto_5, crypto_9, museum_6, vaccine_5; lost: gaming_9, vaccine_4
- **planpool** (dev80_hfx1, 11): crypto_4, crypto_5, crypto_9, disaster_4, gaming_4, insider_10, insider_6, museum_1, museum_6, museum_7, vaccine_6
  - newly correct: crypto_5, crypto_9, disaster_4, gaming_4, insider_10, insider_6, museum_1; lost: —
- **planpool_v1** (dev80_hfx1, 11): archeology_3, crypto_4, crypto_5, crypto_9, insider_6, insider_8, insider_9, museum_3, museum_6, museum_7, vaccine_5
  - newly correct: archeology_3, crypto_5, insider_8, insider_9, museum_7; lost: gaming_3, insider_4, vaccine_6
- solved by all methods (dev80_hfx1): crypto_4, crypto_5, crypto_9, insider_6, museum_6
- solved by any method: dev80_v1 13 → dev80_hfx1 19

## Ambiguity recall and process metrics (mean per task)

| metric | baseline dev80_v1 → dev80_hfx1 | planpool dev80_v1 → dev80_hfx1 | planpool_v1 dev80_v1 → dev80_hfx1 |
|---|---|---|---|
| ambiguity recall | 0.355 → 0.269 | 0.458 → 0.45 | 0.567 → 0.546 |
| questions answered | 2.1 → 1.3 | 2.44 → 2.14 | 3.38 → 3.25 |
| turns | 17.9 → 20.1 | 19.9 → 22.3 | 18.6 → 21.5 |
| execute calls | 3.36 → 5.05 | 2.76 → 4.33 | 0.75 → 3.67 |
| submits | 2.49 → 2.88 | 2.46 → 2.69 | 2.35 → 1.93 |
| budget used | 20.5 → 20 | 20.3 → 20.3 | 20.2 → 20.4 |
| forced submit (count) | 76 → 72 | 77 → 70 | 73 → 72 |
| est. cost $ | 0.0208 → 0.0243 | 0.0227 → 0.0278 | 0.0235 → 0.0282 |
| agent tokens in | 2.12e+05 → 2.62e+05 | 2.35e+05 → 2.96e+05 | 2.36e+05 → 2.91e+05 |

## Failure category (batch_report)

| category | baseline dev80_v1 → dev80_hfx1 | planpool dev80_v1 → dev80_hfx1 | planpool_v1 dev80_v1 → dev80_hfx1 |
|---|---|---|---|
| no_submission | 1 → 1 | 3 → 3 | 1 → 4 |
| success | 6 → 10 | 4 → 11 | 9 → 11 |
| wrong_result_budget_exhausted | 73 → 69 | 73 → 66 | 70 → 65 |

## Harness-fix events in dev80_hfx1 (from traces)

| event | baseline | planpool | planpool_v1 |
|---|---|---|---|
| bounce_empty | 5 | 2 | 2 |
| bounce_error | 42 | 36 | 4 |
| forced_broken_submit->last_ok_sql | 4 | 3 | 1 |
| forced_no_submit->last_ok_sql | 6 | 4 | 5 |
| low_budget_warning | 75 | 73 | 75 |
