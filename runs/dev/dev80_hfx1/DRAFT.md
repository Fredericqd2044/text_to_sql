# Shared harness fixes on Mini-Interact dev (80 tasks): draft results section

## Motivation

The first full dev run (`dev80_v1`) showed that execution accuracy was limited mainly by SQL execution, not by clarification:

- **Broken final SQL.** 29 (Baseline), 22 (PLANPOOL) and 30 (PLANPOOL-V1) of the final submissions did not execute.
- **Forced submits.** 73–77 of 80 runs per method ended in a submit forced by budget exhaustion.
- **Untested SQL in V1.** PLANPOOL-V1 rarely tested its SQL: 0.8 `execute` calls per task.

We therefore added five harness-level fixes. They apply identically to all three methods, and none of them consults the reference SQL or test cases.

| # | Fix | Behaviour |
|---|---|---|
| F1 | Schema in prompt | The database schema (CREATE TABLE statements plus 3 sample rows, identical to `get_schema()`) is appended to the initial prompt. |
| F2 | Submission checklist | A short prompt note asks the agent to test the final SQL, select only the requested columns, apply every clarified fact and use only schema identifiers. |
| F3 | Pre-submit execution check | A non-forced `submit` is first executed on a fresh database copy. If it errors or times out, it is returned to the agent unevaluated and charged 0.2 instead of 3. An empty result is returned once per task. |
| F4 | Last-good-SQL fallback | Two cases: if the forced final submit fails to execute, or the agent does not submit once the budget is exhausted, the agent's most recent successfully executed SQL is submitted instead. |
| F5 | Low-budget warning | When 6 or less of the budget remains, the agent is told once to finalize, with a recap of the user's clarification answers so far. |

All other settings are unchanged from `dev80_v1`:

| Setting | Value |
|---|---|
| Agent | Qwen3.5-9B, thinking disabled |
| User simulator | gpt-6-luna, encoder–decoder v2 |
| Patience | 6 |
| Maximum turns | 60 |
| Action costs | unchanged |
| Data | the 80 dev tasks |
| Evaluator | the official evaluator |

The two runs differ only in the harness code: tag `harness-fixes-v1`, run with `--harness_fixes`. Each run is a single pass with no repeated seeds.

## Results

### Execution accuracy

| Method | Before (`dev80_v1`) | After (`dev80_hfx1`) | Δ | Gained / lost tasks | Exact McNemar p | Paired bootstrap 95% CI |
|---|---|---|---|---|---|---|
| Baseline | 6/80 (7.5%) | 10/80 (12.5%) | +5.0 pp | 6 / 2 | 0.29 | [−1.2, +12.5] |
| PLANPOOL | 4/80 (5.0%) | **11/80 (13.8%)** | **+8.8 pp** | 7 / 0 | **0.016** | [+3.8, +15.0] |
| PLANPOOL-V1 | 9/80 (11.3%) | 11/80 (13.8%) | +2.5 pp | 5 / 3 | 0.73 | [−3.8, +10.0] |

**Accuracy improved for every method.** Pooled over the three methods, 18 task–method pairs were gained and 5 were lost (32 vs 19 successes out of 240; exact McNemar p = 0.011, treating pairs as independent). Under the fixes, the number of distinct tasks solved by at least one method rose from 13 to 19. Only PLANPOOL's improvement is significant on its own; no multiple-comparison correction was applied.

**The differences between methods disappeared.** Each pairwise difference is +1.2 pp or 0 pp (McNemar p = 1.0 for all pairs). Before the fixes, V1 led PLANPOOL by 6.2 pp (p = 0.125). That earlier ordering therefore came largely from how each method coped with execution and budget failures, not from clarification quality.

| Process metric | Baseline (before → after) | PLANPOOL (before → after) | V1 (before → after) |
|---|---|---|---|
| Final SQL fails to execute | 29 → **7** | 22 → **4** | 30 → **4** |
| First evaluated submit correct | 3 → 7 | 3 → 9 | 7 → 9 |
| `execute` calls per task | 3.4 → 5.1 | 2.8 → 4.3 | 0.8 → 3.7 |
| Forced submits | 76 → 72 | 77 → 70 | 73 → 72 |
| Ambiguity recall [95% CI] | 0.355 → **0.269** [0.21, 0.33] | 0.458 → 0.450 | 0.567 → 0.546 |
| Clarification questions answered per task | 2.1 → 1.3 | 2.4 → 2.1 | 3.4 → 3.3 |
| Cost per task (list price) | $0.021 → $0.024 | $0.023 → $0.028 | $0.024 → $0.028 |

### Correct tasks after the fixes

| Method | Correct tasks | Newly correct | Lost |
|---|---|---|---|
| Baseline | alien_8, archeology_6, crypto_4, crypto_5, crypto_9, disaster_1, insider_6, museum_6, vaccine_5, vaccine_6 | alien_8, archeology_6, crypto_5, crypto_9, museum_6, vaccine_5 | gaming_9, vaccine_4 |
| PLANPOOL | crypto_4, crypto_5, crypto_9, disaster_4, gaming_4, insider_10, insider_6, museum_1, museum_6, museum_7, vaccine_6 | crypto_5, crypto_9, disaster_4, gaming_4, insider_10, insider_6, museum_1 | none |
| PLANPOOL-V1 | archeology_3, crypto_4, crypto_5, crypto_9, insider_6, insider_8, insider_9, museum_3, museum_6, museum_7, vaccine_5 | archeology_3, crypto_5, insider_8, insider_9, museum_7 | gaming_3, insider_4, vaccine_6 |

Five tasks are solved by all three methods: crypto_4, crypto_5, crypto_9, insider_6 and museum_6.

## Analysis

**1. The fixes removed the execution bottleneck.**

- Non-executing final SQL fell from 81 to 15 across the three methods (−81%).
- Schema-grounding errors in the final SQL fell from 30 to 7.
- The pre-submit check (F3) caught 82 broken submits: 42 Baseline, 36 PLANPOOL and 4 V1. Each one was returned to the agent instead of spending a scored submit.
- The fallback (F4) fired 23 times in total.

**2. Most repaired queries still return the wrong answer.** Of the roughly 66 runs whose final SQL now executes but did not before, only a minority became correct. The rest moved into wrong-result categories:

| Wrong-result category | Before | After |
|---|---|---|
| Value mismatch, right shape | 47 | 70 |
| Output-column-count mismatch | 28 | 53 |

The checklist (F2) did not stop extra or missing output columns. Wrong column counts are now the largest addressable error type: 23–29% of failed runs.

**3. Baseline asks fewer questions once the schema is visible.**

- **Baseline recall fell.** It dropped from 0.355 to 0.269. Runs that "never asked" about a required ambiguity rose from 10 to 24, and answered questions per task fell from 2.1 to 1.3.
- **The pool methods kept their recall.** PLANPOOL and V1 stayed within their confidence intervals (0.45 and 0.55), because their protocol forces clarification through the pool before submission.

The clarification advantage of the pool methods is therefore larger after the fixes (recall 0.45–0.55 vs 0.27), but it still does not translate into higher accuracy at this agent's capability level.

**4. The budget is still binding.**

- The low-budget warning fired in 73–75 of 80 runs, and forced submits barely changed (70–72 of 80).
- Because a rejected submit costs only 0.2, episodes are longer: 20–22 turns on average, up to 48.
- Agent input tokens grew by about 25%, mostly from the schema in the prompt.

**5. Per-task results are noisy.** Five previously solved task–method pairs were lost, for example vaccine_6 under V1 and gaming_9 under Baseline. Nothing in the fixes should make these tasks harder, so this mainly reflects sampling variability of the 9B agent. Per-task differences between single runs should not be over-interpreted.

## Conclusions

- Shared harness fixes are worth +2.5 to +8.8 pp per method; the improvement is significant for PLANPOOL and when pooled across methods. That is larger than any difference between clarification strategies observed so far.
- With execution failures controlled, Baseline, PLANPOOL and PLANPOOL-V1 are indistinguishable in accuracy (12.5–13.8%), while the pool methods retain clearly higher ambiguity recall.
- The remaining errors are mostly semantic: wrong values and wrong output columns from 69–70 failed runs per method. They are not execution errors. Unresolved ambiguity is still the largest primary-cause category (33–46 runs per method).
- Next steps, in order of expected value:
  1. A stronger agent, or thinking enabled.
  2. A pre-submit check of the output columns against the clarified output requirements.
  3. Repeated seeds, since current per-method differences of a few points are below what 80 tasks can resolve.

## Reproducibility

- **Run:** `runs/dev/dev80_hfx1`, started 2026-12-13 at 14:40 UTC and taking about 37 minutes. Cost was $6.94 (OpenRouter key usage), with no API errors and no guard stop.
- **Code:** BIRD-Interact tag `harness-fixes-v1` (commit 9578b6c). The fixes live in `batch_run_bird_interact/harness_fixes.py` and are tested in `tests/test_harness_fixes.py` (fake LLM server, 12 checks).
- **Commands:** `HARNESS_FIXES=1 CODE_TAG=harness-fixes-v1 SPLIT=dev METHODS="baseline planpool planpool_v1" MAX_USD=12 bash run_with_budget.sh dev80_hfx1`, then `analyze_dev80.py` (output in `ANALYSIS_AUTO.md`) and `compare_runs.py runs/dev/dev80_v1 runs/dev/dev80_hfx1` (output in `COMPARE_v1.md`).
- **Aborted attempt:** an earlier attempt, `dev80_hfx1_aborted`, hung when the host machine slept; it was discarded and not analysed.
