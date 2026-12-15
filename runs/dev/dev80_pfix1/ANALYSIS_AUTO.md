# Automatic analysis: dev80_pfix1

methods: planpool_fixed; n=80; bootstrap B=10000, seed 12345. Success = official evaluator (phase1_completed). Reference SQL used only for post-hoc diagnosis.

## 1. Execution accuracy

| subset | n | planpool_fixed |
|---|---|---|
| all | 80 | 7/80 = 0.087 [0.04, 0.17] |
| all (GT-evaluable) | 76 | 7/76 = 0.092 [0.05, 0.18] |
| pilot10 | 10 | 1/10 = 0.100 [0.02, 0.40] |
| pilot10 (GT-evaluable) | 10 | 1/10 = 0.100 [0.02, 0.40] |
| rest70 | 70 | 6/70 = 0.086 [0.04, 0.17] |
| rest70 (GT-evaluable) | 66 | 6/66 = 0.091 [0.04, 0.18] |

95% Wilson intervals.

## 2. Paired comparisons (same tasks)

| subset | A vs B | A only | B only | both | neither | diff A−B [95% paired bootstrap] | exact McNemar p |
|---|---|---|---|---|---|---|---|

No multiple-comparison correction; three pairwise tests per subset. The all-80 rows are primary.

## 3. Process metrics (all tasks in this run)

| metric | planpool_fixed |
|---|---|
| mean ambiguity recall [95% CI] | 0.460 [0.404, 0.517] |
| questions answered / task | 2.19 |
| formula/calculation questions (share) | 48 (0.27) |
| non-informative answers (labeled()/unlabeled()) | 13 |
| runs attempting disabled ask | 0 |
| pool_add total / duplicate | 29 / 0 |
| pool_drop total | 5 |
| first pool_generate turn (mean) | 11.5 |
| execute calls / task | 3.3 |
| SQL errors: schema-grounding / other | 154 / 118 |
| shell-quote-mangled SQL | 56 |
| mean turns | 21.9 |
| mean budget used / total | 19.9 / 18.9 |
| forced submit (budget exhausted) | 72 |
| no submission | 0 |
| ended at max_turns | 1 |
| agent tokens in / out (M) | 26.21 / 0.895 |
| user-sim tokens in / out (M) | 1.31 / 0.046 |
| cost: list-price estimate | $2.440 ($0.0305/task) |
| cost: actual billed (apportioned by list share) | $1.818 |

Actual billed total (OpenRouter key usage delta): $1.818. The methods run concurrently on one key, so per-method actual cost is apportioned by list-price share.

### Key metrics by subset

| subset | method | recall | questions/task | forced submit | no submission | mean turns | list cost |
|---|---|---|---|---|---|---|---|
| all | planpool_fixed | 0.460 | 2.23 | 72 | 0 | 21.9 | $2.440 |
| pilot10 | planpool_fixed | 0.575 | 2.80 | 9 | 0 | 23.3 | $0.328 |
| rest70 | planpool_fixed | 0.444 | 2.14 | 63 | 0 | 21.7 | $2.112 |

## 4. Final-submission diagnosis vs reference (executed read-only on pristine DB templates)

| category | planpool_fixed |
|---|---|
| success | 7 |
| blocked_by_pool_gate | 1 |
| empty_result | 2 |
| output_column_count_mismatch | 19 |
| row_count_mismatch | 17 |
| same_rowset_rejected_by_evaluator(order/format) | 2 |
| sql_error_schema_grounding | 1 |
| sql_error_syntax_other | 8 |
| value_mismatch_same_shape | 23 |

Heuristic: rows rounded to 2 decimals, compared as multisets; the official evaluator's success label is authoritative. Schema grounding = 'no such column/table' or ambiguous column.

## 5. Clarification→SQL transfer and V2-addressable failures

Relevant fact = a number or schema identifier that the user simulator stated in an answer, that is absent from the initial question, and that occurs in the reference SQL. Transferred = it also occurs in the agent's final submitted SQL. Lost = obtained from the user but missing from the final SQL. Lexical proxy, so it can't see facts that were paraphrased.

| metric | planpool_fixed |
|---|---|
| runs_with_relevant | 51 |
| relevant | 155 |
| transferred | 126 |
| transfer rate | 0.81 |
| failed runs | 73 |
| any_V2_addressable | 29 (40%) |
| lost_clarified_fact | 12 (16%) |
| output_mismatch | 19 (26%) |
| empty_result | 2 (3%) |
| not_addressable:sql_error | 8 (11%) |
| not_addressable:no_submission | 1 (1%) |
| not_addressable:no_clarification | 3 (4%) |
| not_addressable:other_wrong_result | 32 (44%) |

V2-addressable = a failed run with ≥1 lost clarified fact, an output-column-count mismatch, or an empty result. These are the three things the ledger plus pre-submit check target; a run can carry several flags. This is an upper bound on what V2 could fix, not a prediction.

- planpool_fixed lost-fact examples: alien_4: lost ['0.001', '0.3', '0.7', '50', 'artsrcprob', 'natsrcprob']; archeology_1: lost ['first']; archeology_4: lost ['logmethod']; archeology_8: lost ['10']; gaming_2: lost ['bluetooth', 'first']; gaming_9: lost ['1', '10', '100', '30']; museum_3: lost ['critical']; insider_2: lost ['1']; insider_4: lost ['100']; vaccine_1: lost ['year']; vaccine_4: lost ['broken', 'confirmed']; vaccine_9: lost ['date']

## 6. Subgroup accuracy (pre-registered categories; exploratory)


### all (n=80)

| dimension | group | n | planpool_fixed | planpool_fixed−baseline [95% CI] |
|---|---|---|---|
| ambiguity count | high(>=4) | 37 | 2 (0.05 [0.01,0.18]) |  |
| ambiguity count | low(<=2) | 14 | 2 (0.14 [0.04,0.40]) |  |
| ambiguity count | mid(3) | 29 | 3 (0.10 [0.04,0.26]) |  |
| ambiguity type | intent/semantic involved | 30 | 0 (0.00 [0.00,0.11]) |  |
| ambiguity type | knowledge-only | 16 | 3 (0.19 [0.07,0.43]) |  |
| ambiguity type | schema-linking involved | 34 | 4 (0.12 [0.05,0.27]) |  |
| formula items to obtain | 0-1 formula items | 27 | 2 (0.07 [0.02,0.23]) |  |
| formula items to obtain | 2 formula items | 24 | 2 (0.08 [0.02,0.26]) |  |
| formula items to obtain | >=3 formula items | 29 | 3 (0.10 [0.04,0.26]) |  |
| SQL complexity | complex(>=10) | 32 | 1 (0.03 [0.01,0.16]) |  |
| SQL complexity | medium(5-9) | 25 | 1 (0.04 [0.01,0.20]) |  |
| SQL complexity | simple(<=4) | 23 | 5 (0.22 [0.10,0.42]) |  |
| DB complexity | large(>=12) | 20 | 2 (0.10 [0.03,0.30]) |  |
| DB complexity | medium(10-11) | 30 | 3 (0.10 [0.03,0.26]) |  |
| DB complexity | small(<=9 tables) | 30 | 2 (0.07 [0.02,0.21]) |  |

### rest70 (n=70)

| dimension | group | n | planpool_fixed | planpool_fixed−baseline [95% CI] |
|---|---|---|---|
| ambiguity count | high(>=4) | 31 | 1 (0.03 [0.01,0.16]) |  |
| ambiguity count | low(<=2) | 14 | 2 (0.14 [0.04,0.40]) |  |
| ambiguity count | mid(3) | 25 | 3 (0.12 [0.04,0.30]) |  |
| ambiguity type | intent/semantic involved | 26 | 0 (0.00 [0.00,0.13]) |  |
| ambiguity type | knowledge-only | 16 | 3 (0.19 [0.07,0.43]) |  |
| ambiguity type | schema-linking involved | 28 | 3 (0.11 [0.04,0.27]) |  |
| formula items to obtain | 0-1 formula items | 24 | 1 (0.04 [0.01,0.20]) |  |
| formula items to obtain | 2 formula items | 21 | 2 (0.10 [0.03,0.29]) |  |
| formula items to obtain | >=3 formula items | 25 | 3 (0.12 [0.04,0.30]) |  |
| SQL complexity | complex(>=10) | 28 | 1 (0.04 [0.01,0.18]) |  |
| SQL complexity | medium(5-9) | 21 | 0 (0.00 [0.00,0.15]) |  |
| SQL complexity | simple(<=4) | 21 | 5 (0.24 [0.11,0.45]) |  |
| DB complexity | large(>=12) | 17 | 2 (0.12 [0.03,0.34]) |  |
| DB complexity | medium(10-11) | 27 | 2 (0.07 [0.02,0.23]) |  |
| DB complexity | small(<=9 tables) | 26 | 2 (0.08 [0.02,0.24]) |  |

Small cells give wide intervals. Treat subgroup differences as hypothesis-generating, not as findings.

## 7. Paired success/failure (task lists)


Non-discriminative tasks: all methods fail 73, all succeed 7, discriminative 0.

| dimension | group | all-fail / n |
|---|---|---|
| ambiguity count | high(>=4) | 35 / 37 |
| ambiguity count | low(<=2) | 12 / 14 |
| ambiguity count | mid(3) | 26 / 29 |
| ambiguity type | intent/semantic involved | 30 / 30 |
| ambiguity type | knowledge-only | 13 / 16 |
| ambiguity type | schema-linking involved | 30 / 34 |
| formula items to obtain | 0-1 formula items | 25 / 27 |
| formula items to obtain | 2 formula items | 22 / 24 |
| formula items to obtain | >=3 formula items | 26 / 29 |
| SQL complexity | complex(>=10) | 31 / 32 |
| SQL complexity | medium(5-9) | 24 / 25 |
| SQL complexity | simple(<=4) | 18 / 23 |
| DB complexity | large(>=12) | 18 / 20 |
| DB complexity | medium(10-11) | 27 / 30 |
| DB complexity | small(<=9 tables) | 28 / 30 |

## 8. Failure taxonomy (one primary cause per failed run, in precedence order)

1. **budget exhaustion**: no submission (budget or turns ran out). 2. **tool usage**: final submit blocked by the pool gate. 3. **schema grounding**: final SQL fails with no such column/table or an ambiguous column. 4. **SQL generation (syntax/runtime)**: any other execution error in the final SQL. 5. **SQL generation (clarified fact not used)**: the user stated a fact in the reference SQL, and the final SQL lacks it. 6. **ambiguity resolution**: the encoder marked fewer than all critical ambiguities as addressed; split into never asked vs asked but still unresolved. 7. **SQL generation (all resolved, wrong result)**: everything else.

Secondary flags (not exclusive): forced submit (budget exhausted before a voluntary submit), ≥1 schema-grounding error during the episode, ≥1 attempt of the disabled ask.


**all**

| primary cause | planpool_fixed |
|---|---|
| budget exhaustion | 0 |
| tool usage | 1 |
| schema grounding | 1 |
| SQL generation (syntax/runtime) | 8 |
| SQL generation (clarified fact not used) | 11 |
| ambiguity resolution (never asked) | 5 |
| ambiguity resolution (asked, still unresolved) | 45 |
| SQL generation (all resolved, wrong result) | 2 |
| *flag: forced submit among failures* | 72 |
| *flag: ≥1 schema error in episode (failed runs)* | 48 |

**pilot10**

| primary cause | planpool_fixed |
|---|---|
| budget exhaustion | 0 |
| tool usage | 0 |
| schema grounding | 0 |
| SQL generation (syntax/runtime) | 1 |
| SQL generation (clarified fact not used) | 3 |
| ambiguity resolution (never asked) | 0 |
| ambiguity resolution (asked, still unresolved) | 5 |
| SQL generation (all resolved, wrong result) | 0 |
| *flag: forced submit among failures* | 9 |
| *flag: ≥1 schema error in episode (failed runs)* | 7 |

**rest70**

| primary cause | planpool_fixed |
|---|---|
| budget exhaustion | 0 |
| tool usage | 1 |
| schema grounding | 1 |
| SQL generation (syntax/runtime) | 7 |
| SQL generation (clarified fact not used) | 8 |
| ambiguity resolution (never asked) | 5 |
| ambiguity resolution (asked, still unresolved) | 40 |
| SQL generation (all resolved, wrong result) | 2 |
| *flag: forced submit among failures* | 63 |
| *flag: ≥1 schema error in episode (failed runs)* | 41 |

## 9. Potential evaluation artifacts (official scoring unchanged)

- Failed runs whose final result equals the reference as a multiset (rounded to 2 dp), so the evaluator rejected them on order or formatting: 2: disaster_6[planpool_fixed], vaccine_2[planpool_fixed]
- gt_fails_own_evaluator (3): insider_1(✗), vaccine_1(✗), vaccine_2(✗)
- known_defect (1): disaster_9(✗)
- time_dependent_gt (5): insider_1(✗), vaccine_1(✗), vaccine_2(✗), vaccine_7(✗), vaccine_9(✗)
- single_row_result (7): alien_7(✗), museum_1(✗), crypto_1(✗), crypto_5(✗), insider_2(✗), insider_5(✗), insider_8(✗)
- order_sensitive tasks: 47/80. Tie order on these can flip the result: see the multiset matches above.

Sensitivity: accuracy excluding gt_fails_own_evaluator, known_defect and time_dependent_gt tasks:

| subset | n | planpool_fixed |
|---|---|---|
| clean | 74 | 0.095 |
