# Automatic analysis: dryrun_dev80_3m

methods: baseline, planpool, planpool_v1; n=80; bootstrap B=10000, seed 12345. Success = official evaluator (phase1_completed). Reference SQL used only for post-hoc diagnosis.

## 1. Execution accuracy

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| all | 80 | 0/80 = 0.000 [0.00, 0.05] | 0/80 = 0.000 [0.00, 0.05] | 0/80 = 0.000 [0.00, 0.05] |
| all (GT-evaluable) | 76 | 0/76 = 0.000 [0.00, 0.05] | 0/76 = 0.000 [0.00, 0.05] | 0/76 = 0.000 [0.00, 0.05] |
| pilot10 | 10 | 0/10 = 0.000 [0.00, 0.28] | 0/10 = 0.000 [0.00, 0.28] | 0/10 = 0.000 [0.00, 0.28] |
| pilot10 (GT-evaluable) | 10 | 0/10 = 0.000 [0.00, 0.28] | 0/10 = 0.000 [0.00, 0.28] | 0/10 = 0.000 [0.00, 0.28] |
| rest70 | 70 | 0/70 = 0.000 [0.00, 0.05] | 0/70 = 0.000 [0.00, 0.05] | 0/70 = 0.000 [0.00, 0.05] |
| rest70 (GT-evaluable) | 66 | 0/66 = 0.000 [0.00, 0.06] | 0/66 = 0.000 [0.00, 0.06] | 0/66 = 0.000 [0.00, 0.06] |

95% Wilson intervals.

## 2. Paired comparisons (same tasks)

| subset | A vs B | A only | B only | both | neither | diff A−B [95% paired bootstrap] | exact McNemar p |
|---|---|---|---|---|---|---|---|
| all | planpool vs baseline | 0 | 0 | 0 | 80 | +0.000 [+0.000, +0.000] | 1.000 |
| all | planpool_v1 vs baseline | 0 | 0 | 0 | 80 | +0.000 [+0.000, +0.000] | 1.000 |
| all | planpool_v1 vs planpool | 0 | 0 | 0 | 80 | +0.000 [+0.000, +0.000] | 1.000 |
| pilot10 | planpool vs baseline | 0 | 0 | 0 | 10 | +0.000 [+0.000, +0.000] | 1.000 |
| pilot10 | planpool_v1 vs baseline | 0 | 0 | 0 | 10 | +0.000 [+0.000, +0.000] | 1.000 |
| pilot10 | planpool_v1 vs planpool | 0 | 0 | 0 | 10 | +0.000 [+0.000, +0.000] | 1.000 |
| rest70 | planpool vs baseline | 0 | 0 | 0 | 70 | +0.000 [+0.000, +0.000] | 1.000 |
| rest70 | planpool_v1 vs baseline | 0 | 0 | 0 | 70 | +0.000 [+0.000, +0.000] | 1.000 |
| rest70 | planpool_v1 vs planpool | 0 | 0 | 0 | 70 | +0.000 [+0.000, +0.000] | 1.000 |

No multiple-comparison correction; three pairwise tests per subset. The all-80 rows are primary.

## 3. Process metrics (all tasks in this run)

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| mean ambiguity recall [95% CI] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| questions answered / task | 1.00 | 1.00 | 1.00 |
| formula/calculation questions (share) | 0 (0.00) | 0 (0.00) | 0 (0.00) |
| non-informative answers (labeled()/unlabeled()) | 0 | 0 | 0 |
| runs attempting disabled ask | - | 0 | 0 |
| pool_add total / duplicate | - | 0 / 0 | 0 / 0 |
| pool_drop total | - | 0 | 0 |
| first pool_generate turn (mean) | - | 1.0 | 1.0 |
| execute calls / task | 0.0 | 0.0 | 0.0 |
| SQL errors: schema-grounding / other | 0 / 0 | 0 / 0 | 0 / 0 |
| shell-quote-mangled SQL | 0 | 0 | 0 |
| mean turns | 7.0 | 8.0 | 8.0 |
| mean budget used / total | 19.9 / 18.9 | 19.9 / 18.9 | 19.9 / 18.9 |
| forced submit (budget exhausted) | 80 | 80 | 80 |
| no submission | 0 | 0 | 0 |
| ended at max_turns | 0 | 0 | 0 |
| agent tokens in / out (M) | 1.60 / 0.011 | 2.03 / 0.013 | 2.48 / 0.013 |
| user-sim tokens in / out (M) | 0.53 / 0.003 | 0.53 / 0.003 | 0.53 / 0.003 |
| cost: list-price estimate | $0.189 ($0.0024/task) | $0.225 ($0.0028/task) | $0.262 ($0.0033/task) |
| cost: actual billed (apportioned by list share) | n/a | n/a | n/a |

Actual billed total (OpenRouter key usage delta): n/a. The methods run concurrently on one key, so per-method actual cost is apportioned by list-price share.

### Key metrics by subset

| subset | method | recall | questions/task | forced submit | no submission | mean turns | list cost |
|---|---|---|---|---|---|---|---|
| all | baseline | 0.000 | 1.00 | 80 | 0 | 7.0 | $0.189 |
| all | planpool | 0.000 | 1.00 | 80 | 0 | 8.0 | $0.225 |
| all | planpool_v1 | 0.000 | 1.00 | 80 | 0 | 8.0 | $0.262 |
| pilot10 | baseline | 0.000 | 1.00 | 10 | 0 | 7.2 | $0.024 |
| pilot10 | planpool | 0.000 | 1.00 | 10 | 0 | 8.2 | $0.029 |
| pilot10 | planpool_v1 | 0.000 | 1.00 | 10 | 0 | 8.2 | $0.034 |
| rest70 | baseline | 0.000 | 1.00 | 70 | 0 | 6.9 | $0.165 |
| rest70 | planpool | 0.000 | 1.00 | 70 | 0 | 7.9 | $0.196 |
| rest70 | planpool_v1 | 0.000 | 1.00 | 70 | 0 | 7.9 | $0.228 |

## 4. Final-submission diagnosis vs reference (executed read-only on pristine DB templates)

| category | baseline | planpool | planpool_v1 |
|---|---|---|---|
| output_column_count_mismatch | 75 | 75 | 75 |
| row_count_mismatch | 3 | 3 | 3 |
| value_mismatch_same_shape | 2 | 2 | 2 |

Heuristic: rows rounded to 2 decimals, compared as multisets; the official evaluator's success label is authoritative. Schema grounding = 'no such column/table' or ambiguous column.

## 5. Clarification→SQL transfer and V2-addressable failures

Relevant fact = a number or schema identifier that the user simulator stated in an answer, that is absent from the initial question, and that occurs in the reference SQL. Transferred = it also occurs in the agent's final submitted SQL. Lost = obtained from the user but missing from the final SQL. Lexical proxy, so it can't see facts that were paraphrased.

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| runs_with_relevant | 0 | 0 | 0 |
| relevant | 0 | 0 | 0 |
| transferred | 0 | 0 | 0 |
| transfer rate | 0.00 | 0.00 | 0.00 |
| failed runs | 80 | 80 | 80 |
| any_V2_addressable | 75 (94%) | 75 (94%) | 75 (94%) |
| lost_clarified_fact | 0 (0%) | 0 (0%) | 0 (0%) |
| output_mismatch | 75 (94%) | 75 (94%) | 75 (94%) |
| empty_result | 0 (0%) | 0 (0%) | 0 (0%) |
| not_addressable:sql_error | 0 (0%) | 0 (0%) | 0 (0%) |
| not_addressable:no_submission | 0 (0%) | 0 (0%) | 0 (0%) |
| not_addressable:no_clarification | 0 (0%) | 0 (0%) | 0 (0%) |
| not_addressable:other_wrong_result | 5 (6%) | 5 (6%) | 5 (6%) |

V2-addressable = a failed run with ≥1 lost clarified fact, an output-column-count mismatch, or an empty result. These are the three things the ledger plus pre-submit check target; a run can carry several flags. This is an upper bound on what V2 could fix, not a prediction.


## 6. Subgroup accuracy (pre-registered categories; exploratory)


### all (n=80)

| dimension | group | n | baseline | planpool | planpool_v1 | planpool−baseline [95% CI] | planpool_v1−baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| ambiguity count | high(>=4) | 37 | 0 (0.00 [0.00,0.09]) | 0 (0.00 [0.00,0.09]) | 0 (0.00 [0.00,0.09]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity count | low(<=2) | 14 | 0 (0.00 [0.00,0.22]) | 0 (0.00 [0.00,0.22]) | 0 (0.00 [0.00,0.22]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity count | mid(3) | 29 | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity type | intent/semantic involved | 30 | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity type | knowledge-only | 16 | 0 (0.00 [0.00,0.19]) | 0 (0.00 [0.00,0.19]) | 0 (0.00 [0.00,0.19]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity type | schema-linking involved | 34 | 0 (0.00 [0.00,0.10]) | 0 (0.00 [0.00,0.10]) | 0 (0.00 [0.00,0.10]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | 0-1 formula items | 27 | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | 2 formula items | 24 | 0 (0.00 [0.00,0.14]) | 0 (0.00 [0.00,0.14]) | 0 (0.00 [0.00,0.14]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | >=3 formula items | 29 | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | complex(>=10) | 32 | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | medium(5-9) | 25 | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | simple(<=4) | 23 | 0 (0.00 [0.00,0.14]) | 0 (0.00 [0.00,0.14]) | 0 (0.00 [0.00,0.14]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | large(>=12) | 20 | 0 (0.00 [0.00,0.16]) | 0 (0.00 [0.00,0.16]) | 0 (0.00 [0.00,0.16]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | medium(10-11) | 30 | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | small(<=9 tables) | 30 | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |

### rest70 (n=70)

| dimension | group | n | baseline | planpool | planpool_v1 | planpool−baseline [95% CI] | planpool_v1−baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| ambiguity count | high(>=4) | 31 | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | 0 (0.00 [0.00,0.11]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity count | low(<=2) | 14 | 0 (0.00 [0.00,0.22]) | 0 (0.00 [0.00,0.22]) | 0 (0.00 [0.00,0.22]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity count | mid(3) | 25 | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity type | intent/semantic involved | 26 | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity type | knowledge-only | 16 | 0 (0.00 [0.00,0.19]) | 0 (0.00 [0.00,0.19]) | 0 (0.00 [0.00,0.19]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity type | schema-linking involved | 28 | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | 0-1 formula items | 24 | 0 (0.00 [0.00,0.14]) | 0 (0.00 [0.00,0.14]) | 0 (0.00 [0.00,0.14]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | 2 formula items | 21 | 0 (0.00 [0.00,0.15]) | 0 (0.00 [0.00,0.15]) | 0 (0.00 [0.00,0.15]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | >=3 formula items | 25 | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | complex(>=10) | 28 | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | medium(5-9) | 21 | 0 (0.00 [0.00,0.15]) | 0 (0.00 [0.00,0.15]) | 0 (0.00 [0.00,0.15]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | simple(<=4) | 21 | 0 (0.00 [0.00,0.15]) | 0 (0.00 [0.00,0.15]) | 0 (0.00 [0.00,0.15]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | large(>=12) | 17 | 0 (0.00 [0.00,0.18]) | 0 (0.00 [0.00,0.18]) | 0 (0.00 [0.00,0.18]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | medium(10-11) | 27 | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | 0 (0.00 [0.00,0.12]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | small(<=9 tables) | 26 | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | 0 (0.00 [0.00,0.13]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |

Small cells give wide intervals. Treat subgroup differences as hypothesis-generating, not as findings.

## 7. Paired success/failure (task lists)

- **pilot10, planpool ✓ / baseline ✗ (0)**: —
- **pilot10, baseline ✓ / planpool ✗ (0)**: —
- **rest70, planpool ✓ / baseline ✗ (0)**: —
- **rest70, baseline ✓ / planpool ✗ (0)**: —
- **pilot10, planpool_v1 ✓ / baseline ✗ (0)**: —
- **pilot10, baseline ✓ / planpool_v1 ✗ (0)**: —
- **rest70, planpool_v1 ✓ / baseline ✗ (0)**: —
- **rest70, baseline ✓ / planpool_v1 ✗ (0)**: —
- **pilot10, planpool_v1 ✓ / planpool ✗ (0)**: —
- **pilot10, planpool ✓ / planpool_v1 ✗ (0)**: —
- **rest70, planpool_v1 ✓ / planpool ✗ (0)**: —
- **rest70, planpool ✓ / planpool_v1 ✗ (0)**: —

Non-discriminative tasks: all methods fail 80, all succeed 0, discriminative 0.

| dimension | group | all-fail / n |
|---|---|---|
| ambiguity count | high(>=4) | 37 / 37 |
| ambiguity count | low(<=2) | 14 / 14 |
| ambiguity count | mid(3) | 29 / 29 |
| ambiguity type | intent/semantic involved | 30 / 30 |
| ambiguity type | knowledge-only | 16 / 16 |
| ambiguity type | schema-linking involved | 34 / 34 |
| formula items to obtain | 0-1 formula items | 27 / 27 |
| formula items to obtain | 2 formula items | 24 / 24 |
| formula items to obtain | >=3 formula items | 29 / 29 |
| SQL complexity | complex(>=10) | 32 / 32 |
| SQL complexity | medium(5-9) | 25 / 25 |
| SQL complexity | simple(<=4) | 23 / 23 |
| DB complexity | large(>=12) | 20 / 20 |
| DB complexity | medium(10-11) | 30 / 30 |
| DB complexity | small(<=9 tables) | 30 / 30 |

## 8. Failure taxonomy (one primary cause per failed run, in precedence order)

1. **budget exhaustion**: no submission (budget or turns ran out). 2. **tool usage**: final submit blocked by the pool gate. 3. **schema grounding**: final SQL fails with no such column/table or an ambiguous column. 4. **SQL generation (syntax/runtime)**: any other execution error in the final SQL. 5. **SQL generation (clarified fact not used)**: the user stated a fact in the reference SQL, and the final SQL lacks it. 6. **ambiguity resolution**: the encoder marked fewer than all critical ambiguities as addressed; split into never asked vs asked but still unresolved. 7. **SQL generation (all resolved, wrong result)**: everything else.

Secondary flags (not exclusive): forced submit (budget exhausted before a voluntary submit), ≥1 schema-grounding error during the episode, ≥1 attempt of the disabled ask.


**all**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 0 | 0 | 0 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 0 | 0 | 0 |
| SQL generation (syntax/runtime) | 0 | 0 | 0 |
| SQL generation (clarified fact not used) | 0 | 0 | 0 |
| ambiguity resolution (never asked) | 0 | 0 | 0 |
| ambiguity resolution (asked, still unresolved) | 80 | 80 | 80 |
| SQL generation (all resolved, wrong result) | 0 | 0 | 0 |
| *flag: forced submit among failures* | 80 | 80 | 80 |
| *flag: ≥1 schema error in episode (failed runs)* | 0 | 0 | 0 |

**pilot10**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 0 | 0 | 0 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 0 | 0 | 0 |
| SQL generation (syntax/runtime) | 0 | 0 | 0 |
| SQL generation (clarified fact not used) | 0 | 0 | 0 |
| ambiguity resolution (never asked) | 0 | 0 | 0 |
| ambiguity resolution (asked, still unresolved) | 10 | 10 | 10 |
| SQL generation (all resolved, wrong result) | 0 | 0 | 0 |
| *flag: forced submit among failures* | 10 | 10 | 10 |
| *flag: ≥1 schema error in episode (failed runs)* | 0 | 0 | 0 |

**rest70**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 0 | 0 | 0 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 0 | 0 | 0 |
| SQL generation (syntax/runtime) | 0 | 0 | 0 |
| SQL generation (clarified fact not used) | 0 | 0 | 0 |
| ambiguity resolution (never asked) | 0 | 0 | 0 |
| ambiguity resolution (asked, still unresolved) | 70 | 70 | 70 |
| SQL generation (all resolved, wrong result) | 0 | 0 | 0 |
| *flag: forced submit among failures* | 70 | 70 | 70 |
| *flag: ≥1 schema error in episode (failed runs)* | 0 | 0 | 0 |

## 9. Potential evaluation artifacts (official scoring unchanged)

- Failed runs whose final result equals the reference as a multiset (rounded to 2 dp), so the evaluator rejected them on order or formatting: 0: none
- gt_fails_own_evaluator (3): insider_1(✗/✗/✗), vaccine_1(✗/✗/✗), vaccine_2(✗/✗/✗)
- known_defect (1): disaster_9(✗/✗/✗)
- time_dependent_gt (5): insider_1(✗/✗/✗), vaccine_1(✗/✗/✗), vaccine_2(✗/✗/✗), vaccine_7(✗/✗/✗), vaccine_9(✗/✗/✗)
- single_row_result (7): alien_7(✗/✗/✗), museum_1(✗/✗/✗), crypto_1(✗/✗/✗), crypto_5(✗/✗/✗), insider_2(✗/✗/✗), insider_5(✗/✗/✗), insider_8(✗/✗/✗)
- order_sensitive tasks: 47/80. Tie order on these can flip the result: see the multiset matches above.

Sensitivity: accuracy excluding gt_fails_own_evaluator, known_defect and time_dependent_gt tasks:

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| clean | 74 | 0.000 | 0.000 | 0.000 |
