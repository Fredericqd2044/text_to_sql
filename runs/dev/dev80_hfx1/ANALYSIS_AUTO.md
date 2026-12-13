# Automatic analysis: dev80_hfx1

methods: baseline, planpool, planpool_v1; n=80; bootstrap B=10000, seed 12345. Success = official evaluator (phase1_completed). Reference SQL used only for post-hoc diagnosis.

## 1. Execution accuracy

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| all | 80 | 10/80 = 0.125 [0.07, 0.22] | 11/80 = 0.138 [0.08, 0.23] | 11/80 = 0.138 [0.08, 0.23] |
| all (GT-evaluable) | 76 | 10/76 = 0.132 [0.07, 0.23] | 11/76 = 0.145 [0.08, 0.24] | 11/76 = 0.145 [0.08, 0.24] |
| pilot10 | 10 | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] |
| pilot10 (GT-evaluable) | 10 | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] |
| rest70 | 70 | 8/70 = 0.114 [0.06, 0.21] | 9/70 = 0.129 [0.07, 0.23] | 9/70 = 0.129 [0.07, 0.23] |
| rest70 (GT-evaluable) | 66 | 8/66 = 0.121 [0.06, 0.22] | 9/66 = 0.136 [0.07, 0.24] | 9/66 = 0.136 [0.07, 0.24] |

95% Wilson intervals.

## 2. Paired comparisons (same tasks)

| subset | A vs B | A only | B only | both | neither | diff A−B [95% paired bootstrap] | exact McNemar p |
|---|---|---|---|---|---|---|---|
| all | planpool vs baseline | 5 | 4 | 6 | 65 | +0.013 [-0.062, +0.087] | 1.000 |
| all | planpool_v1 vs baseline | 5 | 4 | 6 | 65 | +0.013 [-0.062, +0.087] | 1.000 |
| all | planpool_v1 vs planpool | 5 | 5 | 6 | 64 | +0.000 [-0.075, +0.075] | 1.000 |
| pilot10 | planpool vs baseline | 0 | 0 | 2 | 8 | +0.000 [+0.000, +0.000] | 1.000 |
| pilot10 | planpool_v1 vs baseline | 1 | 1 | 1 | 7 | +0.000 [-0.300, +0.300] | 1.000 |
| pilot10 | planpool_v1 vs planpool | 1 | 1 | 1 | 7 | +0.000 [-0.300, +0.300] | 1.000 |
| rest70 | planpool vs baseline | 5 | 4 | 4 | 57 | +0.014 [-0.071, +0.100] | 1.000 |
| rest70 | planpool_v1 vs baseline | 4 | 3 | 5 | 58 | +0.014 [-0.057, +0.086] | 1.000 |
| rest70 | planpool_v1 vs planpool | 4 | 4 | 5 | 57 | +0.000 [-0.086, +0.071] | 1.000 |

No multiple-comparison correction; three pairwise tests per subset. The all-80 rows are primary.

## 3. Process metrics (all tasks in this run)

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| mean ambiguity recall [95% CI] | 0.269 [0.213, 0.325] | 0.450 [0.389, 0.514] | 0.546 [0.494, 0.599] |
| questions answered / task | 1.30 | 2.14 | 3.24 |
| formula/calculation questions (share) | 50 (0.48) | 59 (0.35) | 99 (0.38) |
| non-informative answers (labeled()/unlabeled()) | 3 | 9 | 17 |
| runs attempting disabled ask | - | 60 | 0 |
| pool_add total / duplicate | - | 11 / 0 | 68 / 4 |
| pool_drop total | - | 0 | 9 |
| first pool_generate turn (mean) | - | 11.6 | 10.9 |
| execute calls / task | 5.0 | 4.3 | 3.7 |
| SQL errors: schema-grounding / other | 76 / 49 | 70 / 66 | 47 / 26 |
| shell-quote-mangled SQL | 18 | 22 | 0 |
| mean turns | 20.1 | 22.3 | 21.5 |
| mean budget used / total | 20.0 / 18.9 | 20.3 / 18.9 | 20.4 / 18.9 |
| forced submit (budget exhausted) | 72 | 70 | 72 |
| no submission | 1 | 3 | 4 |
| ended at max_turns | 0 | 0 | 0 |
| agent tokens in / out (M) | 20.93 / 0.938 | 23.69 / 0.864 | 23.27 / 0.736 |
| user-sim tokens in / out (M) | 0.76 / 0.031 | 1.26 / 0.046 | 1.96 / 0.075 |
| cost: list-price estimate | $1.944 ($0.0243/task) | $2.221 ($0.0278/task) | $2.255 ($0.0282/task) |
| cost: actual billed (apportioned by list share) | $2.100 | $2.400 | $2.436 |

Actual billed total (OpenRouter key usage delta): $6.937. The methods run concurrently on one key, so per-method actual cost is apportioned by list-price share.

### Key metrics by subset

| subset | method | recall | questions/task | forced submit | no submission | mean turns | list cost |
|---|---|---|---|---|---|---|---|
| all | baseline | 0.269 | 1.30 | 72 | 1 | 20.1 | $1.944 |
| all | planpool | 0.450 | 2.14 | 70 | 3 | 22.3 | $2.221 |
| all | planpool_v1 | 0.546 | 3.25 | 72 | 4 | 21.5 | $2.255 |
| pilot10 | baseline | 0.308 | 1.80 | 8 | 0 | 21.6 | $0.261 |
| pilot10 | planpool | 0.392 | 2.10 | 8 | 0 | 22.7 | $0.272 |
| pilot10 | planpool_v1 | 0.608 | 4.10 | 9 | 1 | 19.2 | $0.264 |
| rest70 | baseline | 0.263 | 1.23 | 64 | 1 | 19.8 | $1.683 |
| rest70 | planpool | 0.459 | 2.14 | 62 | 3 | 22.2 | $1.949 |
| rest70 | planpool_v1 | 0.537 | 3.13 | 63 | 3 | 21.8 | $1.991 |

## 4. Final-submission diagnosis vs reference (executed read-only on pristine DB templates)

| category | baseline | planpool | planpool_v1 |
|---|---|---|---|
| success | 10 | 11 | 11 |
| empty_result | 4 | 2 | 6 |
| no_submission | 1 | 3 | 4 |
| output_column_count_mismatch | 20 | 17 | 16 |
| row_count_mismatch | 14 | 16 | 14 |
| same_rowset_rejected_by_evaluator(order/format) | 3 | 1 | 2 |
| sql_error_schema_grounding | 1 | 3 | 3 |
| sql_error_syntax_other | 6 | 1 | 1 |
| value_mismatch_same_shape | 21 | 26 | 23 |

Heuristic: rows rounded to 2 decimals, compared as multisets; the official evaluator's success label is authoritative. Schema grounding = 'no such column/table' or ambiguous column.

## 5. Clarification→SQL transfer and V2-addressable failures

Relevant fact = a number or schema identifier that the user simulator stated in an answer, that is absent from the initial question, and that occurs in the reference SQL. Transferred = it also occurs in the agent's final submitted SQL. Lost = obtained from the user but missing from the final SQL. Lexical proxy, so it can't see facts that were paraphrased.

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| runs_with_relevant | 40 | 48 | 59 |
| relevant | 133 | 169 | 266 |
| transferred | 122 | 157 | 226 |
| transfer rate | 0.92 | 0.93 | 0.85 |
| failed runs | 70 | 69 | 69 |
| any_V2_addressable | 26 (37%) | 22 (32%) | 27 (39%) |
| lost_clarified_fact | 5 (7%) | 5 (7%) | 8 (12%) |
| output_mismatch | 20 (29%) | 17 (25%) | 16 (23%) |
| empty_result | 4 (6%) | 2 (3%) | 6 (9%) |
| not_addressable:sql_error | 6 (9%) | 4 (6%) | 3 (4%) |
| not_addressable:no_submission | 1 (1%) | 3 (4%) | 4 (6%) |
| not_addressable:no_clarification | 15 (21%) | 1 (1%) | 1 (1%) |
| not_addressable:other_wrong_result | 22 (31%) | 39 (57%) | 34 (49%) |

V2-addressable = a failed run with ≥1 lost clarified fact, an output-column-count mismatch, or an empty result. These are the three things the ledger plus pre-submit check target; a run can carry several flags. This is an upper bound on what V2 could fix, not a prediction.

- baseline lost-fact examples: archeology_4: lost ['logmethod']; gaming_9: lost ['100', '30', 'inplagms', 'pollratehz']; crypto_7: lost ['instflow', 'retailflow', 'smartforce', 'whalemotion']; insider_3: lost ['100']; vaccine_1: lost ['year']
- planpool lost-fact examples: archeology_6: lost ['0.5']; gaming_10: lost ['1', '10']; museum_2: lost ['1', '5', 'medium']; insider_5: lost ['trader']; vaccine_1: lost ['year']
- planpool_v1 lost-fact examples: archeology_8: lost ['1', '10']; museum_1: lost ['1']; museum_2: lost ['1', '10', '5', 'medium']; museum_8: lost ['300', 'sensitivitydata']; crypto_7: lost ['quote_depth_snapshot']; vaccine_1: lost ['year']; vaccine_9: lost ['date']; disaster_1: lost ['1']

## 6. Subgroup accuracy (pre-registered categories; exploratory)


### all (n=80)

| dimension | group | n | baseline | planpool | planpool_v1 | planpool−baseline [95% CI] | planpool_v1−baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| ambiguity count | high(>=4) | 37 | 2 (0.05 [0.01,0.18]) | 3 (0.08 [0.03,0.21]) | 3 (0.08 [0.03,0.21]) | +0.03 [-0.05,+0.11] | +0.03 [-0.05,+0.14] |
| ambiguity count | low(<=2) | 14 | 2 (0.14 [0.04,0.40]) | 4 (0.29 [0.12,0.55]) | 3 (0.21 [0.08,0.48]) | +0.14 [+0.00,+0.36] | +0.07 [+0.00,+0.21] |
| ambiguity count | mid(3) | 29 | 6 (0.21 [0.10,0.38]) | 4 (0.14 [0.05,0.31]) | 5 (0.17 [0.08,0.35]) | -0.07 [-0.21,+0.07] | -0.03 [-0.17,+0.10] |
| ambiguity type | intent/semantic involved | 30 | 4 (0.13 [0.05,0.30]) | 5 (0.17 [0.07,0.34]) | 6 (0.20 [0.10,0.37]) | +0.03 [-0.07,+0.13] | +0.07 [-0.07,+0.20] |
| ambiguity type | knowledge-only | 16 | 2 (0.12 [0.03,0.36]) | 1 (0.06 [0.01,0.28]) | 0 (0.00 [0.00,0.19]) | -0.06 [-0.25,+0.12] | -0.12 [-0.31,+0.00] |
| ambiguity type | schema-linking involved | 34 | 4 (0.12 [0.05,0.27]) | 5 (0.15 [0.06,0.30]) | 5 (0.15 [0.06,0.30]) | +0.03 [-0.06,+0.15] | +0.03 [-0.06,+0.12] |
| formula items to obtain | 0-1 formula items | 27 | 4 (0.15 [0.06,0.32]) | 4 (0.15 [0.06,0.32]) | 6 (0.22 [0.11,0.41]) | +0.00 [-0.11,+0.11] | +0.07 [+0.00,+0.19] |
| formula items to obtain | 2 formula items | 24 | 4 (0.17 [0.07,0.36]) | 5 (0.21 [0.09,0.40]) | 4 (0.17 [0.07,0.36]) | +0.04 [-0.08,+0.21] | +0.00 [-0.17,+0.17] |
| formula items to obtain | >=3 formula items | 29 | 2 (0.07 [0.02,0.22]) | 2 (0.07 [0.02,0.22]) | 1 (0.03 [0.01,0.17]) | +0.00 [-0.14,+0.14] | -0.03 [-0.17,+0.07] |
| SQL complexity | complex(>=10) | 32 | 1 (0.03 [0.01,0.16]) | 2 (0.06 [0.02,0.20]) | 2 (0.06 [0.02,0.20]) | +0.03 [-0.06,+0.16] | +0.03 [-0.06,+0.16] |
| SQL complexity | medium(5-9) | 25 | 5 (0.20 [0.09,0.39]) | 4 (0.16 [0.06,0.35]) | 6 (0.24 [0.11,0.43]) | -0.04 [-0.12,+0.00] | +0.04 [+0.00,+0.12] |
| SQL complexity | simple(<=4) | 23 | 4 (0.17 [0.07,0.37]) | 5 (0.22 [0.10,0.42]) | 3 (0.13 [0.05,0.32]) | +0.04 [-0.13,+0.22] | -0.04 [-0.22,+0.13] |
| DB complexity | large(>=12) | 20 | 2 (0.10 [0.03,0.30]) | 3 (0.15 [0.05,0.36]) | 4 (0.20 [0.08,0.42]) | +0.05 [-0.10,+0.20] | +0.10 [-0.10,+0.30] |
| DB complexity | medium(10-11) | 30 | 5 (0.17 [0.07,0.34]) | 4 (0.13 [0.05,0.30]) | 3 (0.10 [0.03,0.26]) | -0.03 [-0.17,+0.07] | -0.07 [-0.17,+0.00] |
| DB complexity | small(<=9 tables) | 30 | 3 (0.10 [0.03,0.26]) | 4 (0.13 [0.05,0.30]) | 4 (0.13 [0.05,0.30]) | +0.03 [-0.07,+0.13] | +0.03 [-0.07,+0.17] |

### rest70 (n=70)

| dimension | group | n | baseline | planpool | planpool_v1 | planpool−baseline [95% CI] | planpool_v1−baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| ambiguity count | high(>=4) | 31 | 1 (0.03 [0.01,0.16]) | 2 (0.06 [0.02,0.21]) | 2 (0.06 [0.02,0.21]) | +0.03 [-0.06,+0.16] | +0.03 [-0.06,+0.16] |
| ambiguity count | low(<=2) | 14 | 2 (0.14 [0.04,0.40]) | 4 (0.29 [0.12,0.55]) | 3 (0.21 [0.08,0.48]) | +0.14 [+0.00,+0.36] | +0.07 [+0.00,+0.21] |
| ambiguity count | mid(3) | 25 | 5 (0.20 [0.09,0.39]) | 3 (0.12 [0.04,0.30]) | 4 (0.16 [0.06,0.35]) | -0.08 [-0.24,+0.08] | -0.04 [-0.20,+0.08] |
| ambiguity type | intent/semantic involved | 26 | 3 (0.12 [0.04,0.29]) | 4 (0.15 [0.06,0.34]) | 5 (0.19 [0.09,0.38]) | +0.04 [-0.08,+0.15] | +0.08 [+0.00,+0.19] |
| ambiguity type | knowledge-only | 16 | 2 (0.12 [0.03,0.36]) | 1 (0.06 [0.01,0.28]) | 0 (0.00 [0.00,0.19]) | -0.06 [-0.25,+0.12] | -0.12 [-0.31,+0.00] |
| ambiguity type | schema-linking involved | 28 | 3 (0.11 [0.04,0.27]) | 4 (0.14 [0.06,0.31]) | 4 (0.14 [0.06,0.31]) | +0.04 [-0.07,+0.14] | +0.04 [-0.07,+0.14] |
| formula items to obtain | 0-1 formula items | 24 | 3 (0.12 [0.04,0.31]) | 3 (0.12 [0.04,0.31]) | 5 (0.21 [0.09,0.40]) | +0.00 [-0.12,+0.12] | +0.08 [+0.00,+0.21] |
| formula items to obtain | 2 formula items | 21 | 3 (0.14 [0.05,0.35]) | 4 (0.19 [0.08,0.40]) | 3 (0.14 [0.05,0.35]) | +0.05 [-0.10,+0.19] | +0.00 [-0.14,+0.14] |
| formula items to obtain | >=3 formula items | 25 | 2 (0.08 [0.02,0.25]) | 2 (0.08 [0.02,0.25]) | 1 (0.04 [0.01,0.20]) | +0.00 [-0.16,+0.16] | -0.04 [-0.16,+0.08] |
| SQL complexity | complex(>=10) | 28 | 1 (0.04 [0.01,0.18]) | 2 (0.07 [0.02,0.23]) | 1 (0.04 [0.01,0.18]) | +0.04 [-0.07,+0.14] | +0.00 [-0.11,+0.11] |
| SQL complexity | medium(5-9) | 21 | 4 (0.19 [0.08,0.40]) | 3 (0.14 [0.05,0.35]) | 5 (0.24 [0.11,0.45]) | -0.05 [-0.14,+0.00] | +0.05 [+0.00,+0.14] |
| SQL complexity | simple(<=4) | 21 | 3 (0.14 [0.05,0.35]) | 4 (0.19 [0.08,0.40]) | 3 (0.14 [0.05,0.35]) | +0.05 [-0.14,+0.24] | +0.00 [-0.19,+0.19] |
| DB complexity | large(>=12) | 17 | 2 (0.12 [0.03,0.34]) | 3 (0.18 [0.06,0.41]) | 4 (0.24 [0.10,0.47]) | +0.06 [-0.12,+0.24] | +0.12 [-0.12,+0.35] |
| DB complexity | medium(10-11) | 27 | 4 (0.15 [0.06,0.32]) | 3 (0.11 [0.04,0.28]) | 2 (0.07 [0.02,0.23]) | -0.04 [-0.19,+0.07] | -0.07 [-0.19,+0.00] |
| DB complexity | small(<=9 tables) | 26 | 2 (0.08 [0.02,0.24]) | 3 (0.12 [0.04,0.29]) | 3 (0.12 [0.04,0.29]) | +0.04 [-0.08,+0.15] | +0.04 [+0.00,+0.12] |

Small cells give wide intervals. Treat subgroup differences as hypothesis-generating, not as findings.

## 7. Paired success/failure (task lists)

- **pilot10, planpool ✓ / baseline ✗ (0)**: —
- **pilot10, baseline ✓ / planpool ✗ (0)**: —
- **rest70, planpool ✓ / baseline ✗ (5)**: gaming_4, museum_1, museum_7, insider_10, disaster_4
- **rest70, baseline ✓ / planpool ✗ (4)**: alien_8, archeology_6, vaccine_5, disaster_1
- **pilot10, planpool_v1 ✓ / baseline ✗ (1)**: insider_8
- **pilot10, baseline ✓ / planpool_v1 ✗ (1)**: vaccine_6
- **rest70, planpool_v1 ✓ / baseline ✗ (4)**: archeology_3, museum_3, museum_7, insider_9
- **rest70, baseline ✓ / planpool_v1 ✗ (3)**: alien_8, archeology_6, disaster_1
- **pilot10, planpool_v1 ✓ / planpool ✗ (1)**: insider_8
- **pilot10, planpool ✓ / planpool_v1 ✗ (1)**: vaccine_6
- **rest70, planpool_v1 ✓ / planpool ✗ (4)**: archeology_3, museum_3, insider_9, vaccine_5
- **rest70, planpool ✓ / planpool_v1 ✗ (4)**: gaming_4, museum_1, insider_10, disaster_4

Non-discriminative tasks: all methods fail 61, all succeed 5, discriminative 14.

| dimension | group | all-fail / n |
|---|---|---|
| ambiguity count | high(>=4) | 31 / 37 |
| ambiguity count | low(<=2) | 10 / 14 |
| ambiguity count | mid(3) | 20 / 29 |
| ambiguity type | intent/semantic involved | 22 / 30 |
| ambiguity type | knowledge-only | 13 / 16 |
| ambiguity type | schema-linking involved | 26 / 34 |
| formula items to obtain | 0-1 formula items | 20 / 27 |
| formula items to obtain | 2 formula items | 17 / 24 |
| formula items to obtain | >=3 formula items | 24 / 29 |
| SQL complexity | complex(>=10) | 27 / 32 |
| SQL complexity | medium(5-9) | 19 / 25 |
| SQL complexity | simple(<=4) | 15 / 23 |
| DB complexity | large(>=12) | 14 / 20 |
| DB complexity | medium(10-11) | 24 / 30 |
| DB complexity | small(<=9 tables) | 23 / 30 |

## 8. Failure taxonomy (one primary cause per failed run, in precedence order)

1. **budget exhaustion**: no submission (budget or turns ran out). 2. **tool usage**: final submit blocked by the pool gate. 3. **schema grounding**: final SQL fails with no such column/table or an ambiguous column. 4. **SQL generation (syntax/runtime)**: any other execution error in the final SQL. 5. **SQL generation (clarified fact not used)**: the user stated a fact in the reference SQL, and the final SQL lacks it. 6. **ambiguity resolution**: the encoder marked fewer than all critical ambiguities as addressed; split into never asked vs asked but still unresolved. 7. **SQL generation (all resolved, wrong result)**: everything else.

Secondary flags (not exclusive): forced submit (budget exhausted before a voluntary submit), ≥1 schema-grounding error during the episode, ≥1 attempt of the disabled ask.


**all**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 1 | 3 | 4 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 1 | 3 | 3 |
| SQL generation (syntax/runtime) | 6 | 1 | 1 |
| SQL generation (clarified fact not used) | 4 | 5 | 7 |
| ambiguity resolution (never asked) | 24 | 3 | 2 |
| ambiguity resolution (asked, still unresolved) | 33 | 46 | 46 |
| SQL generation (all resolved, wrong result) | 1 | 8 | 6 |
| *flag: forced submit among failures* | 70 | 69 | 69 |
| *flag: ≥1 schema error in episode (failed runs)* | 34 | 25 | 25 |

**pilot10**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 0 | 0 | 1 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 0 | 0 | 0 |
| SQL generation (syntax/runtime) | 1 | 1 | 0 |
| SQL generation (clarified fact not used) | 1 | 1 | 1 |
| ambiguity resolution (never asked) | 3 | 1 | 0 |
| ambiguity resolution (asked, still unresolved) | 3 | 5 | 5 |
| SQL generation (all resolved, wrong result) | 0 | 0 | 1 |
| *flag: forced submit among failures* | 8 | 8 | 8 |
| *flag: ≥1 schema error in episode (failed runs)* | 2 | 4 | 3 |

**rest70**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 1 | 3 | 3 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 1 | 3 | 3 |
| SQL generation (syntax/runtime) | 5 | 0 | 1 |
| SQL generation (clarified fact not used) | 3 | 4 | 6 |
| ambiguity resolution (never asked) | 21 | 2 | 2 |
| ambiguity resolution (asked, still unresolved) | 30 | 41 | 41 |
| SQL generation (all resolved, wrong result) | 1 | 8 | 5 |
| *flag: forced submit among failures* | 62 | 61 | 61 |
| *flag: ≥1 schema error in episode (failed runs)* | 32 | 21 | 22 |

## 9. Potential evaluation artifacts (official scoring unchanged)

- Failed runs whose final result equals the reference as a multiset (rounded to 2 dp), so the evaluator rejected them on order or formatting: 6: disaster_10[baseline], gaming_1[baseline], gaming_1[planpool_v1], gaming_4[baseline], gaming_4[planpool_v1], vaccine_2[planpool]
- gt_fails_own_evaluator (3): insider_1(✗/✗/✗), vaccine_1(✗/✗/✗), vaccine_2(✗/✗/✗)
- known_defect (1): disaster_9(✗/✗/✗)
- time_dependent_gt (5): insider_1(✗/✗/✗), vaccine_1(✗/✗/✗), vaccine_2(✗/✗/✗), vaccine_7(✗/✗/✗), vaccine_9(✗/✗/✗)
- single_row_result (7): alien_7(✗/✗/✗), museum_1(✗/✓/✗), crypto_1(✗/✗/✗), crypto_5(✓/✓/✓), insider_2(✗/✗/✗), insider_5(✗/✗/✗), insider_8(✗/✗/✓)
- order_sensitive tasks: 47/80. Tie order on these can flip the result: see the multiset matches above.

Sensitivity: accuracy excluding gt_fails_own_evaluator, known_defect and time_dependent_gt tasks:

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| clean | 74 | 0.135 | 0.149 | 0.149 |
