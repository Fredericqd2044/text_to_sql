| metric | p=6 (runs/test/test220_hfx1) | p=14 (runs/test/test220_v1p14) |
|---|---|---|
| total budget (mean, range) | 18.87 (14–28) | 26.87 (22–36) |
| execution accuracy (EX) [Wilson 95%] | 47/220 (21.4%) [16.5–27.2] | 55/220 (25.0%) [19.7–31.1] |
| ambiguity recall (AR) | 0.589 | 0.562 |
| grounded success (correct AND AR=1) | 8/220 (3.6%) | 7/220 (3.2%) |
| tasks with AR=1 | 33/220 (15.0%) | 31/220 (14.1%) |
| questions answered / task | 3.44 | 3.44 |
| pool_add / task | 0.66 | 0.64 |
| pool_drop total | 11 | 108 |
| tasks with pool modified (≥1 add or drop) | 91/220 (41.4%) | 82/220 (37.3%) |
| forced submits | 176/220 (80.0%) | 162/220 (73.6%) |
| EX | voluntary / forced | 44/44 / 3/176 | 53/58 / 2/162 |
| max_turns reached / no submission | 0 / 2 | 5 / 3 |
| mean budget used | 19.4 | 25.3 |
| mean turns | 18.4 | 23.2 |
| execute calls / task | 2.9 | 4.4 |
| format errors | 1 | 1 |
| API errors / leaks | 0 / 0 | 0 / 0 |
| agent tokens in/out (M) | 60.6 / 2.08 | 80.4 / 2.64 |
| cost, list price (per task) | $5.94 ($0.0270) | $7.64 ($0.0347) |

Paired p=14 − p=6 (same tasks):

| metric | Δ [95% paired bootstrap] | discordant (p14-only / p6-only) | p |
|---|---|---|---|
| EX | +3.6 pp [-1.8, +9.1] | 22 / 14 | 0.243 (exact McNemar) |
| grounded success | -0.5 pp [-3.6, +2.7] | 5 / 6 | 1.000 (exact McNemar) |
| AR | -0.027 [-0.066, +0.011] | 45 higher / 59 lower | 0.2 (sign test) |
| questions / task | -0.00 [-0.23, +0.22] | | |

max_turns tasks at p=14: ['fake_8', 'hulushows_15', 'mental_10', 'news_6', 'virtual_2']
p14-only correct: ['cold_chain_pharma_compliance_6', 'credit_9', 'cybermarket_4', 'cybermarket_9', 'exchange_traded_funds_13', 'exchange_traded_funds_14', 'exchange_traded_funds_19', 'exchange_traded_funds_4', 'households_17', 'households_5', 'hulushows_11', 'labor_certification_applications_4', 'news_3', 'organ_transplant_22', 'reverse_logistics_12', 'reverse_logistics_20', 'reverse_logistics_6', 'robot_2', 'robot_7', 'solar_4', 'solar_5', 'virtual_9']
p6-only correct: ['cold_chain_pharma_compliance_15', 'credit_2', 'credit_4', 'credit_6', 'hulushows_14', 'labor_certification_applications_2', 'news_10', 'news_9', 'organ_transplant_13', 'polar_7', 'reverse_logistics_11', 'reverse_logistics_15', 'robot_1', 'robot_8']
