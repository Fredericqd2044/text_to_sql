# Automatic analysis: pilot10_v3

methods: baseline, planpool, planpool_v1; n=10; bootstrap B=10000, seed 12345. Success = official evaluator (phase1_completed). Reference SQL used only for post-hoc diagnosis.

## 1. Execution accuracy

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| all | 10 | 2/10 = 0.200 [0.06, 0.51] | 1/10 = 0.100 [0.02, 0.40] | 2/10 = 0.200 [0.06, 0.51] |
| all (GT-evaluable) | 10 | 2/10 = 0.200 [0.06, 0.51] | 1/10 = 0.100 [0.02, 0.40] | 2/10 = 0.200 [0.06, 0.51] |
| pilot10 | 10 | 2/10 = 0.200 [0.06, 0.51] | 1/10 = 0.100 [0.02, 0.40] | 2/10 = 0.200 [0.06, 0.51] |
| pilot10 (GT-evaluable) | 10 | 2/10 = 0.200 [0.06, 0.51] | 1/10 = 0.100 [0.02, 0.40] | 2/10 = 0.200 [0.06, 0.51] |

95% Wilson intervals.

## 2. Paired comparisons (same tasks)

| subset | A vs B | A only | B only | both | neither | diff A−B [95% paired bootstrap] | exact McNemar p |
|---|---|---|---|---|---|---|---|
| all | planpool vs baseline | 1 | 2 | 0 | 7 | -0.100 [-0.400, +0.200] | 1.000 |
| all | planpool_v1 vs baseline | 0 | 0 | 2 | 8 | +0.000 [+0.000, +0.000] | 1.000 |
| all | planpool_v1 vs planpool | 2 | 1 | 0 | 7 | +0.100 [-0.200, +0.400] | 1.000 |
| pilot10 | planpool vs baseline | 1 | 2 | 0 | 7 | -0.100 [-0.400, +0.200] | 1.000 |
| pilot10 | planpool_v1 vs baseline | 0 | 0 | 2 | 8 | +0.000 [+0.000, +0.000] | 1.000 |
| pilot10 | planpool_v1 vs planpool | 2 | 1 | 0 | 7 | +0.100 [-0.200, +0.400] | 1.000 |

No multiple-comparison correction; three pairwise tests per subset. The all-80 rows are primary.

## 3. Process metrics (all tasks in this run)

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| mean ambiguity recall [95% CI] | 0.217 [0.092, 0.350] | 0.450 [0.283, 0.600] | 0.633 [0.500, 0.758] |
| questions answered / task | 1.00 | 2.50 | 4.30 |
| formula/calculation questions (share) | 5 (0.50) | 7 (0.28) | 18 (0.42) |
| non-informative answers (labeled()/unlabeled()) | 0 | 1 | 1 |
| runs attempting disabled ask | - | 9 | 0 |
| pool_add total / duplicate | - | 3 / 0 | 14 / 2 |
| pool_drop total | - | 0 | 2 |
| first pool_generate turn (mean) | - | 8.4 | 8.6 |
| execute calls / task | 4.2 | 3.0 | 1.1 |
| SQL errors: schema-grounding / other | 2 / 0 | 8 / 1 | 1 / 1 |
| shell-quote-mangled SQL | 5 | 3 | 0 |
| mean turns | 21.4 | 25.2 | 17.9 |
| mean budget used / total | 20.4 / 19.6 | 21.6 / 19.6 | 19.6 / 19.6 |
| forced submit (budget exhausted) | 9 | 10 | 8 |
| no submission | 0 | 2 | 0 |
| ended at max_turns | 0 | 0 | 0 |
| agent tokens in / out (M) | 2.51 / 0.112 | 3.18 / 0.112 | 2.23 / 0.082 |
| user-sim tokens in / out (M) | 0.07 / 0.004 | 0.20 / 0.007 | 0.33 / 0.013 |
| cost: list-price estimate | $0.232 ($0.0232/task) | $0.301 ($0.0301/task) | $0.234 ($0.0234/task) |
| cost: actual billed (apportioned by list share) | $0.232 | $0.300 | $0.234 |

Actual billed total (OpenRouter key usage delta): $0.766. The methods run concurrently on one key, so per-method actual cost is apportioned by list-price share.

### Key metrics by subset

| subset | method | recall | questions/task | forced submit | no submission | mean turns | list cost |
|---|---|---|---|---|---|---|---|
| all | baseline | 0.217 | 1.00 | 9 | 0 | 21.4 | $0.232 |
| all | planpool | 0.450 | 2.50 | 10 | 2 | 25.2 | $0.301 |
| all | planpool_v1 | 0.633 | 4.30 | 8 | 0 | 17.9 | $0.234 |
| pilot10 | baseline | 0.217 | 1.00 | 9 | 0 | 21.4 | $0.232 |
| pilot10 | planpool | 0.450 | 2.50 | 10 | 2 | 25.2 | $0.301 |
| pilot10 | planpool_v1 | 0.633 | 4.30 | 8 | 0 | 17.9 | $0.234 |

## 4. Final-submission diagnosis vs reference (executed read-only on pristine DB templates)

| category | baseline | planpool | planpool_v1 |
|---|---|---|---|
| success | 2 | 1 | 2 |
| empty_result | 1 | 0 | 0 |
| no_submission | 0 | 2 | 0 |
| output_column_count_mismatch | 2 | 0 | 1 |
| row_count_mismatch | 0 | 1 | 2 |
| sql_error_schema_grounding | 0 | 1 | 0 |
| sql_error_syntax_other | 1 | 1 | 1 |
| value_mismatch_same_shape | 4 | 4 | 4 |

Heuristic: rows rounded to 2 decimals, compared as multisets; the official evaluator's success label is authoritative. Schema grounding = 'no such column/table' or ambiguous column.

## 5. Clarification→SQL transfer and V2-addressable failures

Relevant fact = a number or schema identifier that the user simulator stated in an answer, that is absent from the initial question, and that occurs in the reference SQL. Transferred = it also occurs in the agent's final submitted SQL. Lost = obtained from the user but missing from the final SQL. Lexical proxy, so it can't see facts that were paraphrased.

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| runs_with_relevant | 4 | 7 | 9 |
| relevant | 17 | 22 | 44 |
| transferred | 16 | 19 | 43 |
| transfer rate | 0.94 | 0.86 | 0.98 |
| failed runs | 8 | 9 | 8 |
| any_V2_addressable | 4 (50%) | 0 (0%) | 2 (25%) |
| lost_clarified_fact | 1 (12%) | 0 (0%) | 1 (12%) |
| output_mismatch | 2 (25%) | 0 (0%) | 1 (12%) |
| empty_result | 1 (12%) | 0 (0%) | 0 (0%) |
| not_addressable:sql_error | 1 (12%) | 2 (22%) | 1 (12%) |
| not_addressable:no_submission | 0 (0%) | 2 (22%) | 0 (0%) |
| not_addressable:no_clarification | 1 (12%) | 1 (11%) | 0 (0%) |
| not_addressable:other_wrong_result | 2 (25%) | 4 (44%) | 5 (62%) |

V2-addressable = a failed run with ≥1 lost clarified fact, an output-column-count mismatch, or an empty result. These are the three things the ledger plus pre-submit check target; a run can carry several flags. This is an upper bound on what V2 could fix, not a prediction.

- baseline lost-fact examples: insider_5: lost ['confirmed']
- planpool_v1 lost-fact examples: alien_4: lost ['first']

## 6. Subgroup accuracy (pre-registered categories; exploratory)


### all (n=10)

| dimension | group | n | baseline | planpool | planpool_v1 | planpool−baseline [95% CI] | planpool_v1−baseline [95% CI] |
|---|---|---|---|---|---|---|---|
| ambiguity count | high(>=4) | 6 | 1 (0.17 [0.03,0.56]) | 0 (0.00 [0.00,0.39]) | 1 (0.17 [0.03,0.56]) | -0.17 [-0.50,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity count | mid(3) | 4 | 1 (0.25 [0.05,0.70]) | 1 (0.25 [0.05,0.70]) | 1 (0.25 [0.05,0.70]) | +0.00 [-0.75,+0.75] | +0.00 [+0.00,+0.00] |
| ambiguity type | intent/semantic involved | 4 | 1 (0.25 [0.05,0.70]) | 0 (0.00 [0.00,0.49]) | 1 (0.25 [0.05,0.70]) | -0.25 [-0.75,+0.00] | +0.00 [+0.00,+0.00] |
| ambiguity type | schema-linking involved | 6 | 1 (0.17 [0.03,0.56]) | 1 (0.17 [0.03,0.56]) | 1 (0.17 [0.03,0.56]) | +0.00 [-0.50,+0.50] | +0.00 [+0.00,+0.00] |
| formula items to obtain | 0-1 formula items | 3 | 1 (0.33 [0.06,0.79]) | 1 (0.33 [0.06,0.79]) | 1 (0.33 [0.06,0.79]) | +0.00 [-1.00,+1.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | 2 formula items | 3 | 1 (0.33 [0.06,0.79]) | 0 (0.00 [0.00,0.56]) | 1 (0.33 [0.06,0.79]) | -0.33 [-1.00,+0.00] | +0.00 [+0.00,+0.00] |
| formula items to obtain | >=3 formula items | 4 | 0 (0.00 [0.00,0.49]) | 0 (0.00 [0.00,0.49]) | 0 (0.00 [0.00,0.49]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | complex(>=10) | 4 | 0 (0.00 [0.00,0.49]) | 0 (0.00 [0.00,0.49]) | 0 (0.00 [0.00,0.49]) | +0.00 [+0.00,+0.00] | +0.00 [+0.00,+0.00] |
| SQL complexity | medium(5-9) | 4 | 1 (0.25 [0.05,0.70]) | 1 (0.25 [0.05,0.70]) | 1 (0.25 [0.05,0.70]) | +0.00 [-0.75,+0.75] | +0.00 [+0.00,+0.00] |
| SQL complexity | simple(<=4) | 2 | 1 (0.50 [0.09,0.91]) | 0 (0.00 [0.00,0.66]) | 1 (0.50 [0.09,0.91]) | -0.50 [-1.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | large(>=12) | 3 | 0 (0.00 [0.00,0.56]) | 1 (0.33 [0.06,0.79]) | 0 (0.00 [0.00,0.56]) | +0.33 [+0.00,+1.00] | +0.00 [+0.00,+0.00] |
| DB complexity | medium(10-11) | 3 | 1 (0.33 [0.06,0.79]) | 0 (0.00 [0.00,0.56]) | 1 (0.33 [0.06,0.79]) | -0.33 [-1.00,+0.00] | +0.00 [+0.00,+0.00] |
| DB complexity | small(<=9 tables) | 4 | 1 (0.25 [0.05,0.70]) | 0 (0.00 [0.00,0.49]) | 1 (0.25 [0.05,0.70]) | -0.25 [-0.75,+0.00] | +0.00 [+0.00,+0.00] |

Small cells give wide intervals. Treat subgroup differences as hypothesis-generating, not as findings.

## 7. Paired success/failure (task lists)

- **pilot10, planpool ✓ / baseline ✗ (1)**: museum_8
- **pilot10, baseline ✓ / planpool ✗ (2)**: crypto_4, vaccine_6
- **pilot10, planpool_v1 ✓ / baseline ✗ (0)**: —
- **pilot10, baseline ✓ / planpool_v1 ✗ (0)**: —
- **pilot10, planpool_v1 ✓ / planpool ✗ (2)**: crypto_4, vaccine_6
- **pilot10, planpool ✓ / planpool_v1 ✗ (1)**: museum_8

Non-discriminative tasks: all methods fail 7, all succeed 0, discriminative 3.

| dimension | group | all-fail / n |
|---|---|---|
| ambiguity count | high(>=4) | 5 / 6 |
| ambiguity count | mid(3) | 2 / 4 |
| ambiguity type | intent/semantic involved | 3 / 4 |
| ambiguity type | schema-linking involved | 4 / 6 |
| formula items to obtain | 0-1 formula items | 1 / 3 |
| formula items to obtain | 2 formula items | 2 / 3 |
| formula items to obtain | >=3 formula items | 4 / 4 |
| SQL complexity | complex(>=10) | 4 / 4 |
| SQL complexity | medium(5-9) | 2 / 4 |
| SQL complexity | simple(<=4) | 1 / 2 |
| DB complexity | large(>=12) | 2 / 3 |
| DB complexity | medium(10-11) | 2 / 3 |
| DB complexity | small(<=9 tables) | 3 / 4 |

## 8. Failure taxonomy (one primary cause per failed run, in precedence order)

1. **budget exhaustion**: no submission (budget or turns ran out). 2. **tool usage**: final submit blocked by the pool gate. 3. **schema grounding**: final SQL fails with no such column/table or an ambiguous column. 4. **SQL generation (syntax/runtime)**: any other execution error in the final SQL. 5. **SQL generation (clarified fact not used)**: the user stated a fact in the reference SQL, and the final SQL lacks it. 6. **ambiguity resolution**: the encoder marked fewer than all critical ambiguities as addressed; split into never asked vs asked but still unresolved. 7. **SQL generation (all resolved, wrong result)**: everything else.

Secondary flags (not exclusive): forced submit (budget exhausted before a voluntary submit), ≥1 schema-grounding error during the episode, ≥1 attempt of the disabled ask.


**all**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 0 | 2 | 0 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 0 | 1 | 0 |
| SQL generation (syntax/runtime) | 1 | 1 | 1 |
| SQL generation (clarified fact not used) | 1 | 0 | 1 |
| ambiguity resolution (never asked) | 4 | 1 | 0 |
| ambiguity resolution (asked, still unresolved) | 2 | 4 | 5 |
| SQL generation (all resolved, wrong result) | 0 | 0 | 1 |
| *flag: forced submit among failures* | 8 | 9 | 8 |
| *flag: ≥1 schema error in episode (failed runs)* | 2 | 4 | 1 |

**pilot10**

| primary cause | baseline | planpool | planpool_v1 |
|---|---|---|---|
| budget exhaustion | 0 | 2 | 0 |
| tool usage | 0 | 0 | 0 |
| schema grounding | 0 | 1 | 0 |
| SQL generation (syntax/runtime) | 1 | 1 | 1 |
| SQL generation (clarified fact not used) | 1 | 0 | 1 |
| ambiguity resolution (never asked) | 4 | 1 | 0 |
| ambiguity resolution (asked, still unresolved) | 2 | 4 | 5 |
| SQL generation (all resolved, wrong result) | 0 | 0 | 1 |
| *flag: forced submit among failures* | 8 | 9 | 8 |
| *flag: ≥1 schema error in episode (failed runs)* | 2 | 4 | 1 |

## 9. Potential evaluation artifacts (official scoring unchanged)

- Failed runs whose final result equals the reference as a multiset (rounded to 2 dp), so the evaluator rejected them on order or formatting: 0: none
- gt_fails_own_evaluator (0): 
- known_defect (0): 
- time_dependent_gt (0): 
- single_row_result (2): insider_8(✗/✗/✗), insider_5(✗/✗/✗)
- order_sensitive tasks: 4/10. Tie order on these can flip the result: see the multiset matches above.

Sensitivity: accuracy excluding gt_fails_own_evaluator, known_defect and time_dependent_gt tasks:

| subset | n | baseline | planpool | planpool_v1 |
|---|---|---|---|---|
| clean | 10 | 0.200 | 0.100 | 0.200 |
