# Automatic analysis: dev80_v1

methods: baseline, planpool, planpool_v1; n=80; bootstrap B=10000, seed 12345. Success = official evaluator (phase1_completed). Reference SQL used only for post-hoc diagnosis.

## 1. Execution accuracy

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| all | 80 | 6/80 = 0.075 [0.03, 0.15] | 4/80 = 0.050 [0.02, 0.12] | 9/80 = 0.113 [0.06, 0.20] |
| all (GT-evaluable) | 76 | 6/76 = 0.079 [0.04, 0.16] | 4/76 = 0.053 [0.02, 0.13] | 9/76 = 0.118 [0.06, 0.21] |
| pilot10 | 10 | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] |
| pilot10 (GT-evaluable) | 10 | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] | 2/10 = 0.200 [0.06, 0.51] |
| rest70 | 70 | 4/70 = 0.057 [0.02, 0.14] | 2/70 = 0.029 [0.01, 0.10] | 7/70 = 0.100 [0.05, 0.19] |
| rest70 (GT-evaluable) | 66 | 4/66 = 0.061 [0.02, 0.15] | 2/66 = 0.030 [0.01, 0.10] | 7/66 = 0.106 [0.05, 0.20] |

95% Wilson intervals.

## 2. Paired comparisons (same tasks)

| subset | A vs B | A only | B only | both | neither | diff A−B [95% paired bootstrap] | exact McNemar p |
|---|---|---|---|---|---|---|---|
| all | planpool vs baseline | 2 | 4 | 2 | 72 | -0.025 [-0.087, +0.037] | 0.688 |
| all | planpool_v1 vs baseline | 6 | 3 | 3 | 68 | +0.037 [-0.037, +0.113] | 0.508 |
| all | planpool_v1 vs planpool | 6 | 1 | 3 | 70 | +0.062 [+0.000, +0.125] | 0.125 |
| pilot10 | planpool vs baseline | 0 | 0 | 2 | 8 | +0.000 [+0.000, +0.000] | 1.000 |
| pilot10 | planpool_v1 vs baseline | 0 | 0 | 2 | 8 | +0.000 [+0.000, +0.000] | 1.000 |
| pilot10 | planpool_v1 vs planpool | 0 | 0 | 2 | 8 | +0.000 [+0.000, +0.000] | 1.000 |
| rest70 | planpool vs baseline | 2 | 4 | 0 | 64 | -0.029 [-0.100, +0.043] | 0.688 |
| rest70 | planpool_v1 vs baseline | 6 | 3 | 1 | 60 | +0.043 [-0.043, +0.129] | 0.508 |
| rest70 | planpool_v1 vs planpool | 6 | 1 | 1 | 62 | +0.071 [+0.000, +0.143] | 0.125 |

No multiple-comparison correction; three pairwise tests per subset. The all-80 rows are primary.

## 3. Process metrics (all tasks in this run)

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| mean ambiguity recall [95% CI] | 0.355 [0.297, 0.414] | 0.458 [0.398, 0.516] | 0.567 [0.508, 0.627] |
| questions answered / task | 2.10 | 2.41 | 3.34 |
| formula/calculation questions (share) | 93 (0.55) | 60 (0.31) | 79 (0.30) |
| non-informative answers (labeled()/unlabeled()) | 6 | 6 | 12 |
| runs attempting disabled ask | - | 73 | 0 |
| pool_add total / duplicate | - | 14 / 0 | 45 / 4 |
| pool_drop total | - | 4 | 4 |
| first pool_generate turn (mean) | - | 10.6 | 10.5 |
| execute calls / task | 3.4 | 2.8 | 0.8 |
| SQL errors: schema-grounding / other | 39 / 15 | 36 / 20 | 7 / 8 |
| shell-quote-mangled SQL | 26 | 30 | 0 |
| mean turns | 17.9 | 19.9 | 18.6 |
| mean budget used / total | 20.5 / 18.9 | 20.3 / 18.9 | 20.2 / 18.9 |
| forced submit (budget exhausted) | 76 | 77 | 73 |
| no submission | 1 | 3 | 1 |
| ended at max_turns | 0 | 0 | 0 |
| agent tokens in / out (M) | 16.94 / 0.812 | 18.77 / 0.690 | 18.88 / 0.639 |
| user-sim tokens in / out (M) | 1.28 / 0.055 | 1.48 / 0.050 | 2.00 / 0.074 |
| cost: list-price estimate | $1.660 ($0.0207/task) | $1.815 ($0.0227/task) | $1.882 ($0.0235/task) |
| cost: actual billed (apportioned by list share) | $1.474 | $1.611 | $1.671 |

Actual billed total (OpenRouter key usage delta): $4.755. The methods run concurrently on one key, so per-method actual cost is apportioned by list-price share.

### Key metrics by subset

| subset | method | recall | questions/task | forced submit | no submission | mean turns | list cost |
|---|---|---|---|---|---|---|---|
| all | baseline | 0.355 | 2.10 | 76 | 1 | 17.9 | $1.660 |
| all | planpool | 0.458 | 2.44 | 77 | 3 | 19.9 | $1.815 |
| all | planpool_v1 | 0.567 | 3.38 | 73 | 1 | 18.6 | $1.882 |
| pilot10 | baseline | 0.250 | 1.30 | 8 | 1 | 18.8 | $0.212 |
| pilot10 | planpool | 0.492 | 2.60 | 8 | 0 | 19.0 | $0.212 |
| pilot10 | planpool_v1 | 0.567 | 3.50 | 9 | 0 | 21.3 | $0.264 |
| rest70 | baseline | 0.370 | 2.21 | 68 | 0 | 17.7 | $1.448 |
| rest70 | planpool | 0.453 | 2.41 | 69 | 3 | 20.0 | $1.603 |
| rest70 | planpool_v1 | 0.567 | 3.36 | 64 | 1 | 18.3 | $1.618 |

## 4. Final-submission diagnosis vs reference (executed read-only on pristine DB templates)

| category | baseline | planpool | planpool_v1 |
|---|---|---|---|
| success | 6 | 4 | 9 |
| empty_result | 1 | 4 | 6 |
| no_submission | 1 | 3 | 1 |
| output_column_count_mismatch | 10 | 13 | 5 |
| row_count_mismatch | 14 | 18 | 12 |
| same_rowset_rejected_by_evaluator(order/format) | 2 | 2 | 1 |
| sql_error_schema_grounding | 12 | 4 | 14 |
| sql_error_syntax_other | 17 | 18 | 16 |
| value_mismatch_same_shape | 17 | 14 | 16 |

Heuristic: rows rounded to 2 decimals, compared as multisets; the official evaluator's success label is authoritative. Schema grounding = 'no such column/table' or ambiguous column.

## 5. Clarification→SQL transfer and V2-addressable failures

Relevant fact = a number or schema identifier that the user simulator stated in an answer, that is absent from the initial question, and that occurs in the reference SQL. Transferred = it also occurs in the agent's final submitted SQL. Lost = obtained from the user but missing from the final SQL. Lexical proxy, so it can't see facts that were paraphrased.

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| runs_with_relevant | 47 | 47 | 54 |
| relevant | 180 | 175 | 198 |
| transferred | 171 | 157 | 190 |
| transfer rate | 0.95 | 0.90 | 0.96 |
| failed runs | 74 | 76 | 71 |
| any_V2_addressable | 17 (23%) | 25 (33%) | 16 (23%) |
| lost_clarified_fact | 6 (8%) | 10 (13%) | 5 (7%) |
| output_mismatch | 10 (14%) | 13 (17%) | 5 (7%) |
| empty_result | 1 (1%) | 4 (5%) | 6 (8%) |
| not_addressable:sql_error | 25 (34%) | 18 (24%) | 26 (37%) |
| not_addressable:no_submission | 1 (1%) | 3 (4%) | 1 (1%) |
| not_addressable:no_clarification | 8 (11%) | 0 (0%) | 3 (4%) |
| not_addressable:other_wrong_result | 23 (31%) | 30 (39%) | 25 (35%) |

V2-addressable = a failed run with ≥1 lost clarified fact, an output-column-count mismatch, or an empty result. These are the three things the ledger plus pre-submit check target; a run can carry several flags. This is an upper bound on what V2 could fix, not a prediction.

- baseline lost-fact examples: alien_6: lost ['3', 'anomscore', 'techsigprob']; archeology_8: lost ['1', '10']; crypto_8: lost ['posmagn']; vaccine_1: lost ['date']; vaccine_2: lost ['available']; disaster_7: lost ['first']
- planpool lost-fact examples: alien_7: lost ['0.85', '1', '45', 'first', 'moderate', 'quarter']; archeology_8: lost ['0', '1', '10']; museum_1: lost ['1']; museum_4: lost ['30']; crypto_7: lost ['midquote']; insider_2: lost ['1']; insider_4: lost ['first']; vaccine_9: lost ['0.7', 'incidents']; disaster_1: lost ['first']; disaster_7: lost ['first']
- planpool_v1 lost-fact examples: alien_6: lost ['0.1']; archeology_1: lost ['first']; archeology_7: lost ['50', '85']; gaming_7: lost ['3', 'ipx3']; vaccine_1: lost ['year']

## 6. Subgroup accuracy (pre-registered categories; exploratory)


### all (n=80)

| dimension | group | n | baseline | planpool | planpool_v1 | planpool−baseline [95% CI] | planpool_v1−baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| ambiguity count | high(>=4) | 37 | 2 (0.05 [0.01,0.18]) | 1 (0.03 [0.00,0.14]) | 2 (0.05 [0.01,0.18]) | -0.03 [-0.08,+0.00] | +0.00 [-0.08,+0.08] |
| ambiguity count | low(<=2) | 14 | 0 (0.00 [0.00,0.22]) | 2 (0.14 [0.04,0.40]) | 2 (0.14 [0.04,0.40]) | +0.14 [+0.00,+0.36] | +0.14 [+0.00,+0.36] |
| ambiguity count | mid(3) | 29 | 4 (0.14 [0.05,0.31]) | 1 (0.03 [0.01,0.17]) | 5 (0.17 [0.08,0.35]) | -0.10 [-0.24,+0.00] | +0.03 [-0.10,+0.17] |
| ambiguity type | intent/semantic involved | 30 | 2 (0.07 [0.02,0.21]) | 2 (0.07 [0.02,0.21]) | 5 (0.17 [0.07,0.34]) | +0.00 [-0.10,+0.10] | +0.10 [-0.03,+0.23] |
| ambiguity type | knowledge-only | 16 | 1 (0.06 [0.01,0.28]) | 0 (0.00 [0.00,0.19]) | 1 (0.06 [0.01,0.28]) | -0.06 [-0.19,+0.00] | +0.00 [-0.19,+0.19] |
| ambiguity type | schema-linking involved | 34 | 3 (0.09 [0.03,0.23]) | 2 (0.06 [0.02,0.19]) | 3 (0.09 [0.03,0.23]) | -0.03 [-0.12,+0.06] | +0.00 [-0.09,+0.09] |
| formula items to obtain | 0-1 formula items | 27 | 2 (0.07 [0.02,0.23]) | 2 (0.07 [0.02,0.23]) | 5 (0.19 [0.08,0.37]) | +0.00 [-0.11,+0.11] | +0.11 [-0.04,+0.26] |
| formula items to obtain | 2 formula items | 24 | 3 (0.12 [0.04,0.31]) | 2 (0.08 [0.02,0.26]) | 4 (0.17 [0.07,0.36]) | -0.04 [-0.17,+0.08] | +0.04 [-0.08,+0.21] |
| formula items to obtain | >=3 formula items | 29 | 1 (0.03 [0.01,0.17]) | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | -0.03 [-0.10,+0.00] | -0.03 [-0.10,+0.00] |
| SQL complexity | complex(>=10) | 32 | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | 1 (0.03 [0.01,0.16]) | +0.00 [+0.00,+0.00] | +0.03 [+0.00,+0.09] |
| SQL complexity | medium(5-9) | 25 | 3 (0.12 [0.04,0.30]) | 1 (0.04 [0.01,0.20]) | 6 (0.24 [0.11,0.43]) | -0.08 [-0.20,+0.00] | +0.12 [-0.04,+0.28] |
| SQL complexity | simple(<=4) | 23 | 3 (0.13 [0.05,0.32]) | 3 (0.13 [0.05,0.32]) | 2 (0.09 [0.02,0.27]) | +0.00 [-0.17,+0.17] | -0.04 [-0.17,+0.09] |
| DB complexity | large(>=12) | 20 | 0 (0.00 [0.00,0.16]) | 2 (0.10 [0.03,0.30]) | 2 (0.10 [0.03,0.30]) | +0.10 [+0.00,+0.25] | +0.10 [+0.00,+0.25] |
| DB complexity | medium(10-11) | 30 | 2 (0.07 [0.02,0.21]) | 1 (0.03 [0.01,0.17]) | 2 (0.07 [0.02,0.21]) | -0.03 [-0.10,+0.00] | +0.00 [-0.10,+0.10] |
| DB complexity | small(<=9 tables) | 30 | 4 (0.13 [0.05,0.30]) | 1 (0.03 [0.01,0.17]) | 5 (0.17 [0.07,0.34]) | -0.10 [-0.23,+0.00] | +0.03 [-0.10,+0.17] |

### rest70 (n=70)

| dimension | group | n | baseline | planpool | planpool_v1 | planpool−baseline [95% CI] | planpool_v1−baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| ambiguity count | high(>=4) | 31 | 1 (0.03 [0.01,0.16]) | 0 (0.00 [0.00,0.11]) | 1 (0.03 [0.01,0.16]) | -0.03 [-0.10,+0.00] | +0.00 [-0.10,+0.10] |
| ambiguity count | low(<=2) | 14 | 0 (0.00 [0.00,0.22]) | 2 (0.14 [0.04,0.40]) | 2 (0.14 [0.04,0.40]) | +0.14 [+0.00,+0.36] | +0.14 [+0.00,+0.36] |
| ambiguity count | mid(3) | 25 | 3 (0.12 [0.04,0.30]) | 0 (0.00 [0.00,0.13]) | 4 (0.16 [0.06,0.35]) | -0.12 [-0.28,+0.00] | +0.04 [-0.12,+0.20] |
| ambiguity type | intent/semantic involved | 26 | 1 (0.04 [0.01,0.19]) | 1 (0.04 [0.01,0.19]) | 4 (0.15 [0.06,0.34]) | +0.00 [-0.12,+0.12] | +0.12 [-0.04,+0.27] |
| ambiguity type | knowledge-only | 16 | 1 (0.06 [0.01,0.28]) | 0 (0.00 [0.00,0.19]) | 1 (0.06 [0.01,0.28]) | -0.06 [-0.19,+0.00] | +0.00 [-0.19,+0.19] |
| ambiguity type | schema-linking involved | 28 | 2 (0.07 [0.02,0.23]) | 1 (0.04 [0.01,0.18]) | 2 (0.07 [0.02,0.23]) | -0.04 [-0.14,+0.07] | +0.00 [-0.11,+0.11] |
| formula items to obtain | 0-1 formula items | 24 | 1 (0.04 [0.01,0.20]) | 1 (0.04 [0.01,0.20]) | 4 (0.17 [0.07,0.36]) | +0.00 [-0.12,+0.12] | +0.12 [-0.04,+0.29] |
| formula items to obtain | 2 formula items | 21 | 2 (0.10 [0.03,0.29]) | 1 (0.05 [0.01,0.23]) | 3 (0.14 [0.05,0.35]) | -0.05 [-0.19,+0.10] | +0.05 [-0.10,+0.19] |
| formula items to obtain | >=3 formula items | 25 | 1 (0.04 [0.01,0.20]) | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | -0.04 [-0.12,+0.00] | -0.04 [-0.12,+0.00] |
| SQL complexity | complex(>=10) | 28 | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | 1 (0.04 [0.01,0.18]) | +0.00 [+0.00,+0.00] | +0.04 [+0.00,+0.11] |
| SQL complexity | medium(5-9) | 21 | 2 (0.10 [0.03,0.29]) | 0 (0.00 [0.00,0.15]) | 5 (0.24 [0.11,0.45]) | -0.10 [-0.24,+0.00] | +0.14 [-0.05,+0.33] |
| SQL complexity | simple(<=4) | 21 | 2 (0.10 [0.03,0.29]) | 2 (0.10 [0.03,0.29]) | 1 (0.05 [0.01,0.23]) | +0.00 [-0.19,+0.19] | -0.05 [-0.19,+0.10] |
| DB complexity | large(>=12) | 17 | 0 (0.00 [0.00,0.18]) | 2 (0.12 [0.03,0.34]) | 2 (0.12 [0.03,0.34]) | +0.12 [+0.00,+0.29] | +0.12 [+0.00,+0.29] |
| DB complexity | medium(10-11) | 27 | 1 (0.04 [0.01,0.18]) | 0 (0.00 [0.00,0.12]) | 1 (0.04 [0.01,0.18]) | -0.04 [-0.11,+0.00] | +0.00 [-0.11,+0.11] |
| DB complexity | small(<=9 tables) | 26 | 3 (0.12 [0.04,0.29]) | 0 (0.00 [0.00,0.13]) | 4 (0.15 [0.06,0.34]) | -0.12 [-0.23,+0.00] | +0.04 [-0.12,+0.19] |

Small cells give wide intervals. Treat subgroup differences as hypothesis-generating, not as findings.

## 7. Paired success/failure (task lists)

- **pilot10, planpool ✓ / baseline ✗ (0)**: —
- **pilot10, baseline ✓ / planpool ✗ (0)**: —
- **rest70, planpool ✓ / baseline ✗ (2)**: museum_6, museum_7
- **rest70, baseline ✓ / planpool ✗ (4)**: gaming_9, insider_6, vaccine_4, disaster_1
- **pilot10, planpool_v1 ✓ / baseline ✗ (0)**: —
- **pilot10, baseline ✓ / planpool_v1 ✗ (0)**: —
- **rest70, planpool_v1 ✓ / baseline ✗ (6)**: gaming_3, museum_3, museum_6, crypto_9, insider_4, vaccine_5
- **rest70, baseline ✓ / planpool_v1 ✗ (3)**: gaming_9, vaccine_4, disaster_1
- **pilot10, planpool_v1 ✓ / planpool ✗ (0)**: —
- **pilot10, planpool ✓ / planpool_v1 ✗ (0)**: —
- **rest70, planpool_v1 ✓ / planpool ✗ (6)**: gaming_3, museum_3, crypto_9, insider_4, insider_6, vaccine_5
- **rest70, planpool ✓ / planpool_v1 ✗ (1)**: museum_7

Non-discriminative tasks: all methods fail 67, all succeed 2, discriminative 11.

| dimension | group | all-fail / n |
|---|---|---|
| ambiguity count | high(>=4) | 34 / 37 |
| ambiguity count | low(<=2) | 11 / 14 |
| ambiguity count | mid(3) | 22 / 29 |
| ambiguity type | intent/semantic involved | 23 / 30 |
| ambiguity type | knowledge-only | 14 / 16 |
| ambiguity type | schema-linking involved | 30 / 34 |
| formula items to obtain | 0-1 formula items | 21 / 27 |
| formula items to obtain | 2 formula items | 18 / 24 |
| formula items to obtain | >=3 formula items | 28 / 29 |
| SQL complexity | complex(>=10) | 31 / 32 |
| SQL complexity | medium(5-9) | 18 / 25 |
| SQL complexity | simple(<=4) | 18 / 23 |
| DB complexity | large(>=12) | 17 / 20 |
| DB complexity | medium(10-11) | 27 / 30 |
| DB complexity | small(<=9 tables) | 23 / 30 |

## 8. Failure taxonomy (one primary cause per failed run, in precedence order)

1. **budget exhaustion**: no submission (budget or turns ran out). 2. **tool usage**: final submit blocked by the pool gate. 3. **schema grounding**: final SQL fails with no such column/table or an ambiguous column. 4. **SQL generation (syntax/runtime)**: any other execution error in the final SQL. 5. **SQL generation (clarified fact not used)**: the user stated a fact in the reference SQL, and the final SQL lacks it. 6. **ambiguity resolution**: the encoder marked fewer than all critical ambiguities as addressed; split into never asked vs asked but still unresolved. 7. **SQL generation (all resolved, wrong result)**: everything else.

Secondary flags (not exclusive): forced submit (budget exhausted before a voluntary submit), ≥1 schema-grounding error during the episode, ≥1 attempt of the disabled ask.


**all**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 1 | 3 | 1 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 12 | 4 | 14 |
| SQL generation (syntax/runtime) | 17 | 18 | 16 |
| SQL generation (clarified fact not used) | 2 | 6 | 1 |
| ambiguity resolution (never asked) | 10 | 0 | 3 |
| ambiguity resolution (asked, still unresolved) | 31 | 42 | 30 |
| SQL generation (all resolved, wrong result) | 1 | 3 | 6 |
| *flag: forced submit among failures* | 74 | 76 | 71 |
| *flag: ≥1 schema error in episode (failed runs)* | 30 | 32 | 29 |

**pilot10**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 1 | 0 | 0 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 2 | 0 | 2 |
| SQL generation (syntax/runtime) | 2 | 3 | 1 |
| SQL generation (clarified fact not used) | 0 | 0 | 0 |
| ambiguity resolution (never asked) | 1 | 0 | 1 |
| ambiguity resolution (asked, still unresolved) | 2 | 5 | 4 |
| SQL generation (all resolved, wrong result) | 0 | 0 | 0 |
| *flag: forced submit among failures* | 8 | 8 | 8 |
| *flag: ≥1 schema error in episode (failed runs)* | 3 | 2 | 4 |

**rest70**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 0 | 3 | 1 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 10 | 4 | 12 |
| SQL generation (syntax/runtime) | 15 | 15 | 15 |
| SQL generation (clarified fact not used) | 2 | 6 | 1 |
| ambiguity resolution (never asked) | 9 | 0 | 2 |
| ambiguity resolution (asked, still unresolved) | 29 | 37 | 26 |
| SQL generation (all resolved, wrong result) | 1 | 3 | 6 |
| *flag: forced submit among failures* | 66 | 68 | 63 |
| *flag: ≥1 schema error in episode (failed runs)* | 27 | 30 | 25 |

## 9. Potential evaluation artifacts (official scoring unchanged)

- Failed runs whose final result equals the reference as a multiset (rounded to 2 dp), so the evaluator rejected them on order or formatting: 5: disaster_6[planpool], disaster_6[planpool_v1], gaming_4[baseline], vaccine_1[baseline], vaccine_1[planpool]
- gt_fails_own_evaluator (3): insider_1(✗/✗/✗), vaccine_1(✗/✗/✗), vaccine_2(✗/✗/✗)
- known_defect (1): disaster_9(✗/✗/✗)
- time_dependent_gt (5): insider_1(✗/✗/✗), vaccine_1(✗/✗/✗), vaccine_2(✗/✗/✗), vaccine_7(✗/✗/✗), vaccine_9(✗/✗/✗)
- single_row_result (7): alien_7(✗/✗/✗), museum_1(✗/✗/✗), crypto_1(✗/✗/✗), crypto_5(✗/✗/✗), insider_2(✗/✗/✗), insider_5(✗/✗/✗), insider_8(✗/✗/✗)
- order_sensitive tasks: 47/80. Tie order on these can flip the result: see the multiset matches above.

Sensitivity: accuracy excluding gt_fails_own_evaluator, known_defect and time_dependent_gt tasks:

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| clean | 74 | 0.081 | 0.054 | 0.122 |
