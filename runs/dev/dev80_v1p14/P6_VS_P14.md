| metric | p=6 (runs/dev/dev80_hfx1) | p=14 (runs/dev/dev80_v1p14) |
|---|---|---|
| total budget (mean, range) | 18.85 (14–24) | 26.85 (22–32) |
| execution accuracy (EX) [Wilson 95%] | 11/80 (13.8%) [7.9–23.0] | 17/80 (21.2%) [13.7–31.4] |
| ambiguity recall (AR) | 0.546 | 0.608 |
| grounded success (correct AND AR=1) | 2/80 (2.5%) | 5/80 (6.2%) |
| tasks with AR=1 | 8/80 (10.0%) | 17/80 (21.2%) |
| questions answered / task | 3.25 | 3.65 |
| pool_add / task | 0.85 | 0.76 |
| pool_drop total | 9 | 3 |
| tasks with pool modified (≥1 add or drop) | 41/80 (51.2%) | 35/80 (43.8%) |
| forced submits | 72/80 (90.0%) | 61/80 (76.2%) |
| EX | voluntary / forced | 8/8 / 3/72 | 16/19 / 1/61 |
| max_turns reached / no submission | 0 / 4 | 3 / 0 |
| mean budget used | 20.4 | 26.2 |
| mean turns | 21.5 | 27.1 |
| execute calls / task | 3.7 | 2.9 |
| format errors | 2 | 1 |
| API errors / leaks | 0 / 0 | 0 / 0 |
| agent tokens in/out (M) | 23.3 / 0.74 | 40.0 / 1.31 |
| cost, list price (per task) | $2.25 ($0.0282) | $3.74 ($0.0468) |

Paired p=14 − p=6 (same tasks):

| metric | Δ [95% paired bootstrap] | discordant (p14-only / p6-only) | p |
|---|---|---|---|
| EX | +7.5 pp [-2.5, +17.5] | 12 / 6 | 0.238 (exact McNemar) |
| grounded success | +3.8 pp [-1.2, +8.8] | 4 / 1 | 0.375 (exact McNemar) |
| AR | +0.062 [+0.000, +0.126] | 23 higher / 16 lower | 0.34 (sign test) |
| questions / task | +0.40 [+0.01, +0.80] | | |

max_turns tasks at p=14: ['disaster_1', 'insider_10', 'museum_10']
p14-only correct: ['alien_2', 'alien_3', 'archeology_6', 'crypto_6', 'crypto_8', 'disaster_2', 'disaster_4', 'gaming_5', 'insider_2', 'insider_4', 'vaccine_4', 'vaccine_6']
p6-only correct: ['archeology_3', 'crypto_5', 'insider_9', 'museum_3', 'museum_7', 'vaccine_5']
