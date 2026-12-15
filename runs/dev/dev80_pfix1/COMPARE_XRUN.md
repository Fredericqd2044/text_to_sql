# Cross-run paired comparison (n = 80 dev tasks)

## Execution accuracy and ambiguity recall

| method [run] | correct | accuracy [Wilson 95% CI] | mean ambiguity recall [bootstrap 95% CI] |
|---|---|---|---|
| planpool_fixed [dev80_pfix1] | 7/80 | 8.8% [4.3%–17.0%] | 0.460 [0.404–0.516] |
| baseline [dev80_hfx1] | 10/80 | 12.5% [6.9%–21.5%] | 0.269 [0.212–0.328] |
| planpool [dev80_hfx1] | 11/80 | 13.8% [7.9%–23.0%] | 0.450 [0.386–0.515] |
| planpool_v1 [dev80_hfx1] | 11/80 | 13.8% [7.9%–23.0%] | 0.546 [0.493–0.598] |
| planpool [dev80_v1] | 4/80 | 5.0% [2.0%–12.2%] | 0.458 [0.397–0.516] |
| planpool_v1 [dev80_v1] | 9/80 | 11.2% [6.0%–20.0%] | 0.567 [0.505–0.628] |

## Paired tests: planpool_fixed [dev80_pfix1] vs each reference

Accuracy: discordant pairs, exact McNemar p (two-sided), paired bootstrap 95% CI of the difference (focal − reference, B = 10,000, seed 12345).  
Recall: per-task sign test (exact binomial on tasks where recall differs) and paired bootstrap CI of the mean difference.

| reference | focal only ✓ | reference only ✓ | Δ accuracy | McNemar p | 95% CI Δacc | recall ↑ / ↓ tasks | sign-test p | Δ recall | 95% CI Δrecall |
|---|---|---|---|---|---|---|---|---|---|
| baseline [dev80_hfx1] | 3 | 6 | -3.8 pp | 0.508 | [-11.2, +3.8] pp | 35 / 5 | 0.000 | +0.191 | [+0.130, +0.255] |
| planpool [dev80_hfx1] | 4 | 8 | -5.0 pp | 0.388 | [-13.8, +3.8] pp | 27 / 22 | 0.568 | +0.010 | [-0.059, +0.078] |
| planpool_v1 [dev80_hfx1] | 5 | 9 | -5.0 pp | 0.424 | [-13.8, +3.8] pp | 13 / 29 | 0.020 | -0.085 | [-0.142, -0.030] |
| planpool [dev80_v1] | 5 | 2 | +3.8 pp | 0.453 | [-2.5, +10.0] pp | 24 / 19 | 0.542 | +0.003 | [-0.070, +0.074] |
| planpool_v1 [dev80_v1] | 5 | 7 | -2.5 pp | 0.774 | [-11.2, +6.2] pp | 13 / 35 | 0.002 | -0.107 | [-0.172, -0.045] |

## Per-task correctness

| task | planpool_fixed [dev80_pfix1] | baseline [dev80_hfx1] | planpool [dev80_hfx1] | planpool_v1 [dev80_hfx1] | planpool [dev80_v1] | planpool_v1 [dev80_v1] |
|---|---|---|---|---|---|---|
| alien_8 |  | ✓ |  |  |  |  |
| archeology_3 |  |  |  | ✓ |  |  |
| archeology_6 | ✓ | ✓ |  |  |  |  |
| crypto_4 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| crypto_5 |  | ✓ | ✓ | ✓ |  |  |
| crypto_9 |  | ✓ | ✓ | ✓ |  | ✓ |
| disaster_1 | ✓ | ✓ |  |  |  |  |
| disaster_4 |  |  | ✓ |  |  |  |
| disaster_8 | ✓ |  |  |  |  |  |
| gaming_3 |  |  |  |  |  | ✓ |
| gaming_4 | ✓ |  | ✓ |  |  |  |
| gaming_5 | ✓ |  |  |  |  |  |
| insider_10 |  |  | ✓ |  |  |  |
| insider_4 |  |  |  |  |  | ✓ |
| insider_6 |  | ✓ | ✓ | ✓ |  | ✓ |
| insider_8 |  |  |  | ✓ |  |  |
| insider_9 |  |  |  | ✓ |  |  |
| museum_1 |  |  | ✓ |  |  |  |
| museum_3 |  |  |  | ✓ |  | ✓ |
| museum_6 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| museum_7 |  |  | ✓ | ✓ | ✓ |  |
| vaccine_5 |  | ✓ |  | ✓ |  | ✓ |
| vaccine_6 |  | ✓ | ✓ |  | ✓ | ✓ |

Tasks solved by no listed method: 57/80
