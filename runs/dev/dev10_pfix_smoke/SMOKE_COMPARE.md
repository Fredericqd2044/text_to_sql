# Smoke test: planpool_fixed (dev10_pfix_smoke) vs planpool, planpool_v1 (dev80_hfx1), n=10

## Per question

| question | method | correct | recall | ask() (rejected) | pool_generate turn | items gen | pool_next | pool_add | pool_drop | gate rej. | pre-submit bounces | execute | SQL errors | evaluated submits | turns | budget used | forced | agent tok in/out |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| alien_10 | planpool_fixed | ✗ | 0.67 | 0 (0) | 12 | 2 | 3 | 1 | 0 | 0 | 3 | 1 | 0 | 2 | 22 | 19.1/18 | 1 | 282k/9k |
|  | planpool | ✗ | 0.67 | 1 (1) | 9 | 2 | 2 | 0 | 0 | 0 | 0 | 1 | 0 | 4 | 16 | 20.7/18 | 1 | 172k/7k |
|  | planpool_v1 | ✗ | 0.67 | 0 (0) | 1 | 3 | 5 | 4 | 2 | 1 | 0 | 2 | 1 | 2 | 18 | 18.4/18 | 1 | 291k/19k |
| alien_5 | planpool_fixed | ✗ | 0.20 | 0 (0) | 8 | 3 | 3 | 0 | 0 | 0 | 0 | 4 | 0 | 3 | 18 | 22.5/22 | 1 | 220k/11k |
|  | planpool | ✗ | 0.60 | 1 (1) | 5 | 4 | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 3 | 21 | 25.2/22 | 1 | 250k/6k |
|  | planpool_v1 | ✗ | 0.60 | 0 (0) | 6 | 5 | 6 | 1 | 0 | 0 | 0 | 4 | 0 | 2 | 20 | 24.7/22 | 1 | 272k/19k |
| archeology_3 | planpool_fixed | ✗ | 0.40 | 0 (0) | 2 | 2 | 3 | 1 | 0 | 0 | 1 | 0 | 0 | 5 | 12 | 22.2/22 | 1 | 218k/8k |
|  | planpool | ✗ | 0.20 | 1 (1) | 10 | 2 | 3 | 1 | 0 | 1 | 0 | 5 | 0 | 3 | 23 | 23.9/22 | 1 | 414k/17k |
|  | planpool_v1 | ✓ | 0.40 | 0 (0) | 12 | 2 | 6 | 4 | 0 | 0 | 0 | 1 | 0 | 1 | 24 | 21.5/22 | 0 | 311k/5k |
| crypto_5 | planpool_fixed | ✗ | 0.67 | 0 (0) | 9 | 3 | 3 | 0 | 0 | 0 | 0 | 1 | 0 | 3 | 16 | 20.0/18 | 1 | 198k/4k |
|  | planpool | ✓ | 0.67 | 1 (1) | 2 | 3 | 3 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 7 | 10.2/18 | 0 | 72k/1k |
|  | planpool_v1 | ✓ | 0.67 | 0 (0) | 5 | 3 | 3 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 10 | 12.0/18 | 0 | 119k/2k |
| disaster_4 | planpool_fixed | ✗ | 0.33 | 0 (0) | 6 | 2 | 2 | 0 | 0 | 0 | 1 | 5 | 0 | 3 | 17 | 20.7/18 | 1 | 234k/13k |
|  | planpool | ✓ | 0.33 | 1 (1) | 13 | 1 | 1 | 0 | 0 | 0 | 2 | 5 | 0 | 2 | 23 | 19.1/18 | 1 | 303k/12k |
|  | planpool_v1 | ✗ | 0.67 | 0 (0) | 6 | 3 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | 3 | 15 | 19.7/18 | 1 | 196k/19k |
| gaming_7 | planpool_fixed | ✗ | 1.00 | 0 (0) | 21 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 25 | 19.0/16 | 1 | 323k/14k |
|  | planpool | ✗ | 1.00 | 1 (1) | 3 | 3 | 4 | 1 | 0 | 0 | 0 | 3 | 1 | 2 | 13 | 18.2/16 | 1 | 234k/8k |
|  | planpool_v1 | ✗ | 1.00 | 0 (0) | 4 | 4 | 4 | 0 | 0 | 0 | 0 | 7 | 1 | 1 | 16 | 19.5/16 | 1 | 218k/7k |
| insider_10 | planpool_fixed | ✗ | 0.25 | 0 (0) | 5 | 1 | 3 | 3 | 0 | 0 | 3 | 0 | 0 | 4 | 17 | 20.6/20 | 1 | 307k/10k |
|  | planpool | ✓ | 0.25 | 1 (1) | 5 | 2 | 4 | 2 | 0 | 0 | 3 | 4 | 2 | 1 | 19 | 17.3/20 | 0 | 210k/8k |
|  | planpool_v1 | ✗ | 0.25 | 0 (0) | 10 | 2 | 4 | 3 | 1 | 1 | 0 | 2 | 1 | 1 | 29 | 21.2/20 | 1 | 408k/11k |
| museum_7 | planpool_fixed | ✗ | 0.00 | 0 (0) | None | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 7 | 1 | 24 | 19.0/16 | 1 | 309k/9k |
|  | planpool | ✓ | 0.50 | 1 (1) | 2 | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 6 | 6.4/16 | 0 | 64k/1k |
|  | planpool_v1 | ✓ | 1.00 | 0 (0) | 14 | 3 | 3 | 0 | 0 | 1 | 0 | 9 | 2 | 1 | 18 | 19.7/16 | 1 | 220k/4k |
| vaccine_4 | planpool_fixed | ✓ | 1.00 | 0 (0) | 4 | 3 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 8 | 10.5/18 | 0 | 78k/2k |
|  | planpool | ✗ | 1.00 | 1 (1) | 7 | 2 | 3 | 1 | 0 | 0 | 0 | 2 | 0 | 3 | 17 | 19.7/18 | 1 | 178k/5k |
|  | planpool_v1 | ✗ | 1.00 | 0 (0) | 1 | 4 | 4 | 0 | 0 | 0 | 0 | 3 | 0 | 3 | 12 | 20.2/18 | 1 | 156k/12k |
| vaccine_5 | planpool_fixed | ✗ | 0.67 | 0 (0) | 10 | 4 | 4 | 0 | 0 | 1 | 2 | 2 | 1 | 2 | 20 | 21.1/18 | 1 | 326k/12k |
|  | planpool | ✗ | 0.33 | 1 (1) | 20 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 24 | 20.2/18 | 1 | 263k/14k |
|  | planpool_v1 | ✓ | 0.33 | 0 (0) | 28 | 3 | 2 | 1 | 0 | 1 | 0 | 2 | 1 | 1 | 32 | 21.2/18 | 1 | 391k/6k |

## Totals

| metric | planpool_fixed | planpool | planpool_v1 |
|---|---|---|---|
| correct | 1 | 4 | 4 |
| ask() calls | 0 | 10 | 0 |
| pool_next | 27 | 26 | 40 |
| pool_add | 5 | 5 | 13 |
| pool_drop | 0 | 0 | 3 |
| gate rejections | 1 | 1 | 4 |
| pre-submit bounces | 10 | 6 | 0 |
| execute | 22 | 26 | 33 |
| execute SQL errors | 8 | 3 | 6 |
| SQL timeouts seen | 0 | 0 | 0 |
| evaluated submits | 25 | 23 | 16 |
| forced submits | 9 | 7 | 8 |
| format errors | 0 | 0 | 0 |
| turns | 179 | 169 | 194 |
| ambiguity recall (mean) | 0.518 | 0.555 | 0.658 |
| agent tokens in (mean) | 249,984 | 216,504 | 258,770 |
| agent tokens out (mean) | 9,699 | 8,300 | 10,815 |
| user-sim tokens in (mean) | 19,664 | 19,162 | 29,488 |
| est. cost $ (list, sum) | 0.243 | 0.213 | 0.265 |
| pool_generate turn (median) | 8 | 7 | 6 |

## Replay checks (pool ordering, submission gate, budget accounting)

- **planpool_fixed**: all 10 traces consistent
- **planpool**: all 10 traces consistent
- **planpool_v1**: all 10 traces consistent
