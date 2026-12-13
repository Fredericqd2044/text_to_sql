# Self-annotated subset expansion: selection criteria and validation report

**Label:** SELF-ANNOTATED, NOT official BIRD-Interact ground truth. Every record carries
`gt_source = "SELF_ANNOTATED_NOT_OFFICIAL"`. Official GT/test cases require a request to the
BIRD team and were not used.

Frozen dataset: `data/mini-interact/mini_interact_selfgt17.jsonl` (read-only, sha256 in
`checkpoints/selfgt17_frozen.sha256`). It holds 17 tasks: the 5 frozen tasks from
`mini_interact_selfgt5.jsonl`, copied byte-for-byte (the original files and
`selfgt/reference_sql.json` were verified unchanged), plus 12 new validated tasks.

**Target 30 → achieved 17.** The shortfall is deliberate. Quality came first, and about 40 of
the 129 candidates were reviewed within the time budget. The others were either excluded
under the criteria below or deferred as too complex to validate to this standard in time.

## 1. Candidate order (fixed before any validation)
`candidate_order.json`: 129 Mini-Interact tasks that have a LiveSQLBench clear question.
Formatted-string tasks (JSON construction, GROUP_CONCAT, `||`) and the 7 tasks already handled
were removed. The rest are ordered **round-robin across the 18 databases by ascending instance
number**. Candidates were reviewed strictly in this order. No decision looked at, or tried to
predict, Baseline or PLANPOOL behaviour. No agent was run on any new task.

## 2. Inclusion: all five checks must pass (`validate_expansion.py`)
| check | meaning |
|---|---|
| V1 execution | reference SQL runs on the task's SQLite template and returns a non-empty result |
| V2 independent recomputation | a separate Python implementation (row-level loops over raw tables, no SQL logic reuse) reproduces the result (floats to 1e-6; sorted comparison when the task is unordered) |
| V3 evaluator self-pass | the official Mini-Interact evaluator (`ex_base`, the task's `conditions`) accepts the reference against itself |
| V4 wrong-variant rejection | a minimally perturbed reference (threshold, band, column or formula constant changed) is **rejected** by the official evaluator. This shows the test can distinguish answers |
| V5 determinism | for ordered tasks: no exact ties in the sort key between rows that differ, and no tie at a LIMIT cutoff |

The reference is written only from what the benchmark provides: the clear question, the
annotation `sql_snippet`s, the KB and the column meanings. Each task in `tasks.py` records the
reasoning (`notes`) and a confidence level.

## 3. Exclusion criteria (any one excludes; see `exclusions.json` for each decision)
- **C1 definition:** a needed formula or definition is missing, contradictory between snippet and KB, or underspecified.
- **C2 schema:** an ID column, join path or join cardinality is ambiguous or not determinable.
- **C3 intent/granularity:** the question admits several outputs, e.g. filter vs. label, the grouping key, COUNT(*) vs COUNT(DISTINCT), or conflicting limits.
- **C4 determinism/rounding:** ties in ordered output, or values exactly on a rounding boundary where correctness would depend on the rounding implementation.
- **C5 time-dependence:** uses `date('now')`.
- **C6 formatting:** string concatenation, array-valued or free-text output.
- **Deferred (not judged):** multi-CTE or multi-definition tasks that could not be validated to the V1–V5 standard within the time budget.

Counts among the reviewed candidates: 12 included, 32 excluded, 10 deferred. Previously
excluded tasks (alien_3, alien_4) stay excluded.

## 4. Validation results (`expansion_validation.json`)
| task | DB | conf. | rows | ordered | V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|---|---|---|---|---|
| credit_1 | credit | medium | 10 | yes (LIMIT 10) | ✓ | ✓ | ✓ | ✓ | ✓ no cutoff tie |
| crypto_1 | crypto | high | 1 | yes (LIMIT 1) | ✓ | ✓ | ✓ | ✓ | ✓ |
| cybermarket_1 | cybermarket | medium | 31 | yes | ✓ | ✓ | ✓ | ✓ | ✓ 0 ties |
| disaster_1 | disaster | high | 999 | yes | ✓ | ✓ | ✓ | ✓ | ✓ 0 ties |
| virtual_1 | virtual | medium | 6 | yes | ✓ | ✓ | ✓ | ✓ | ✓ 0 ties |
| credit_4 | credit | high | 5 | no | ✓ | ✓ | ✓ | ✓ | n/a |
| cross_db_2 | cross_db | high | 3 | yes | ✓ | ✓ | ✓ | ✓ | ✓ 0 ties |
| disaster_2 | disaster | medium | 999 | yes | ✓ | ✓ | ✓ | ✓ | ✓ 0 ties |
| cross_db_1 | cross_db | medium | 5 | yes (LIMIT 5) | ✓ | ✓ | ✓ | ✓ | ✓ no cutoff tie |
| archeology_3 | archeology | high | 942 | no | ✓ | ✓ | ✓ | ✓ | n/a |
| cross_db_3 | cross_db | high | 10 | yes (LIMIT 10) | ✓ | ✓ | ✓ | ✓ | ✓ no cutoff tie |
| crypto_5 | crypto | high | 1 | no | ✓ | ✓ | ✓ | ✓ | n/a |

disaster_3 passed V1, V3, V4 and V5 but failed V2. Six of its rows sit exactly on a .xx5
rounding boundary, so it was excluded under C4.

**Medium confidence** means the reference rests on one documented, snippet-consistent
assumption. Each is listed in `tasks.py`; the main ones:
- credit_1 uses the expemplref ID and RANK.
- cybermarket_1 uses the riskanalysis→transactions join.
- virtual_1 is computed at row level.
- disaster_2 joins operations to transport via the hub.
- cross_db_1 keeps LEFT-JOIN duplicates.

## 5. Coverage of the 17 tasks
- **Databases (9 of 18):**
  - alien 3, credit 3, cross_db 3
  - crypto 2, disaster 2
  - polar 1, cybermarket 1, virtual 1, archeology 1
- **Critical ambiguities (budget-relevant):**
  - knowledge_linking 22, schema_linking 8, intent 5, semantic 4, lexical 1
  - plus 16 knowledge ambiguities (deleted KB entries)
  - mean of 3.3 critical + knowledge ambiguities per task
- **Non-critical ambiguities:** sort 10, decimal 7, divide_zero 2, join 1, null 1.
- **Output shape:** 11 ordered tasks (3 with LIMIT) and 6 unordered; between 1 and 999 result rows.

## 6. Limitations
- References are self-annotated and may differ from the official GT. 6 of the 17 are medium confidence.
- **Selection bias:** criteria C1–C6 and the deferral rule favour tasks with clear definitions and simple joins. Absolute success rates will probably be higher than on the full benchmark. The paired Baseline-vs-PLANPOOL comparison is less affected, since both methods see the same tasks.
- 9 databases have no task, and the subset is weighted toward credit, cross_db, alien, crypto and disaster.
- The user simulator also receives the reference SQL (as in the official setup). Wrong references therefore distort both the simulator's answers and the scoring.
- With n=17, a difference of fewer than about 4 tasks between methods is not distinguishable from noise.
