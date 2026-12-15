# PlanPool-Fixed on dev80 (patience = 6, harness fixes on): evaluation report

Run `dev80_pfix1`, code tree `5742a98` (`planpool-fixed-v1`), repo commit `2f50ee6`. Agent `qwen/qwen3.5-9b` (thinking off), user simulator `openai/gpt-6-luna` (encoder_decoder v2), patience 6, max_turns 60, 4 threads, same action costs, 80 official dev tasks.
Started 2026-12-14 03:10Z; wall clock 67 min; **$1.82 billed** ($2.44 at list price). No API errors, no guard stop, 80/80 tasks finished.

Comparison runs: `dev80_hfx1` (Baseline, PlanPool, PlanPool-V1; same harness fixes, same models, patience 6) and `dev80_v1` (no harness fixes, for context).
Files in this directory:

- `COMPARE_XRUN.md`: paired statistics.
- `TRACE_COMPARE.md`: per-task tool use and replay checks.
- `ANALYSIS_AUTO.md`: final-SQL diagnosis and failure taxonomy.
- `CASE_STUDY_planpool_fixed.md`: Appendix-D traces.
- `per_sample.csv`.
- Raw traces in `planpool_fixed/`.

## 1. Validation (no implementation issues found)

| check | result |
|---|---|
| tasks finished / API errors / guard stops | 80 / 0 / 0 |
| `ask()` calls (the mismatch PlanPool-Fixed was built to remove) | **0** (PlanPool: 60 masked attempts) |
| replay of pool actions through the engine: POPTOP order, submission gate, budget arithmetic | all 80 traces consistent |
| pool items asked in POPTOP order | yes (replay) |
| offline tests on the pinned tree: unit / harness fixes / PlanPool-Fixed (incl. byte-identical Baseline/PlanPool/V1 prompts vs frozen commit) | 7/7, 12/12, 53/53 pass |
| SQL timeouts (30 s rule) | 0 observed; 572 distinct statements replayed, max 1.7 s |

Two anomalies were investigated. Neither is an implementation bug:

- **Pre-submit bounces: 168, against 38 for PlanPool.** 48 of them come from one task (archeology_9) and 19 from insider_1; 62 of the 168 are byte-identical resubmissions. The cause is the 9B agent looping on the same broken SQL. Each bounce costs only 0.2, which is a property of the shared harness fix F3 and is the same code for all methods.
- **More shell-quote-mangled SQL: 56, against 22 for PlanPool and 18 for Baseline.** These come from the original demo's `submit('...')` single-quote convention, which Baseline, PlanPool and PlanPool-Fixed all keep. V1 uses `submit("...")` and has 0.

## 2. Execution accuracy and ambiguity recall (n = 80, paired on the same tasks)

| method [run] | correct | accuracy [Wilson 95% CI] | ambiguity recall [95% CI] |
|---|---|---|---|
| **PlanPool-Fixed** [pfix1] | **7** | **8.8%** [4.3–17.0] | **0.460** [0.404–0.516] |
| Baseline [hfx1] | 10 | 12.5% [6.9–21.5] | 0.269 [0.212–0.328] |
| PlanPool [hfx1] | 11 | 13.8% [7.9–23.0] | 0.450 [0.386–0.515] |
| PlanPool-V1 [hfx1] | 11 | 13.8% [7.9–23.0] | 0.546 [0.493–0.598] |

Paired tests of PlanPool-Fixed against each method:

- **Accuracy:** discordant pairs, exact McNemar p, and a paired bootstrap 95% CI (B = 10,000).
- **Recall:** per-task sign test and a paired bootstrap CI.

| PlanPool-Fixed vs | Fixed-only ✓ / ref-only ✓ | Δ acc | McNemar p | 95% CI | recall ↑/↓ tasks | sign p | Δ recall [95% CI] |
|---|---|---|---|---|---|---|---|
| Baseline | 3 / 6 | −3.8 pp | 0.51 | [−11.2, +3.8] | 35 / 5 | <0.001 | **+0.191** [+0.130, +0.255] |
| PlanPool | 4 / 8 | −5.0 pp | 0.39 | [−13.8, +3.8] | 27 / 22 | 0.57 | +0.010 [−0.059, +0.078] |
| PlanPool-V1 | 5 / 9 | −5.0 pp | 0.42 | [−13.8, +3.8] | 13 / 29 | 0.020 | **−0.085** [−0.142, −0.030] |

**Interpretation:**

- **Accuracy.** No accuracy difference is significant: every 95% CI contains 0, and the runs are about 80% underpowered for a 5 pp effect.
- **Recall.**
  - PlanPool-Fixed keeps PlanPool's recall (0.460 vs 0.450, no difference) and its large advantage over Baseline.
  - It is significantly below V1, which isolates V1's extra recall (+0.085) as coming from V1's strategy content, not from fixing the ask() mismatch.
- **What fixing the mismatch did:**
  - It removed 60 wasted ask() attempts (about 4% of PlanPool's turns).
  - It did not raise recall or accuracy.
  - The accuracy point estimate is 4 tasks lower, which is within noise.
- **Run-to-run noise is large.** 57 of 80 tasks are solved by none of the six runs listed. PlanPool-Fixed and PlanPool share only 3 of their 7 and 11 solved tasks. Baseline and PlanPool on the same harness share 6 of 10 and 11. The smoke test's vaccine_4 was solved in the smoke run and failed here, with similar clarifications. Differences of 3–5 tasks between single runs should not be read as method effects.

## 3. Process diagnostics

| metric | PlanPool-Fixed | PlanPool | V1 | Baseline |
|---|---|---|---|---|
| forced submits (budget exhausted) | 72/80 (90%) | 70 | 72 | 72 |
| correct episodes that were forced | 0 of 7 | | | |
| mean budget used / mean total | 19.9 / 18.9 | | | |
| ended at max_turns (60) | **1** (archeology_9) | 0 | 0 | 0 |
| pool_generate turn, median (mean) | 9 (11.5) | 9 (11.6) | 8 (10.9) | — |
| episodes that never generated a pool | 4 | 7 | 2 | — |
| questions answered / task | 2.2 | 2.1 | 3.3 | 1.3 |
| pool_next / pool_add / pool_drop | 178 / 29 / 5 | 171 / 11 / 0 | 260 / 68 / 9 | — |
| ask() attempts (masked, 0.2 each) | **0** | 60 | 0 | (104 real asks) |
| submission-gate rejections | 20 | 23 | 16 | — |
| pre-submit bounces (F3) | 168 | 38 | 6 | 47 |
| pool tool errors (add / drop / next / generate) | 16 / 5 / 3 / 0 | 0 / 0 / 0 / 6 | 0 / 0 / 1 / 3 | — |
| execute calls / SQL errors in execute | 262 / 84 | 346 / 75 | 294 / 51 | 404 / 78 |
| agent tokens in, mean per task | 328k | 296k | 291k | 262k |
| cost, list (billed) | $2.44 ($1.82) | $2.22 | $2.26 | $1.94 |

**Invalid tool calls specific to PlanPool-Fixed:**

- **`pool_add` (16 errors):** passing a JSON *array* to `pool_add`, which takes one object, and calling it before `pool_generate`.
- **`pool_drop` (5 errors):** trying to drop items that were already answered, treating drop as "mark resolved".

These come from documenting the extra tools to a 9B model. The original PlanPool prompt never documented these tools, so the agent rarely used them: 11 adds, 0 drops.

**Final-SQL diagnosis** (in `ANALYSIS_AUTO.md`; Baseline / PlanPool / V1 counts from dev80_hfx1):

| category | PlanPool-Fixed | Baseline | PlanPool | V1 |
|---|---|---|---|---|
| value mismatch with the right shape | 23 | 21 | 26 | 23 |
| output-column mismatch | 19 | 20 | 17 | 16 |
| row-count mismatch | 17 | 14 | 16 | 14 |
| SQL error | 9 | 7 | 4 | 4 |
| empty result | 2 | 4 | 2 | 6 |
| no evaluated submission | 1 | 1 | 3 | 4 |

The no-evaluated-submission case is the max_turns loop. Primary failure cause: 45/73 "asked, still unresolved", 11 "clarified fact not used in SQL" and 8 SQL syntax/runtime. Overall, the failures are dominated by SQL generation and unresolved semantics, not by the pool mechanics.

**Budget exhaustion:** 90% of episodes end in a forced submit, the same as all other methods. Every correct PlanPool-Fixed episode was a voluntary submit. This is the main motivation for the patience=14 experiment.

## 4. Does the 30 s SQL timeout affect comparability?

- **This run:** 0 timeouts. Every distinct statement (572) runs in ≤ 1.7 s.
- **dev80_hfx1:** the replay found 2 of 1313 statements over 30 s, both `execute` calls in episodes that failed anyway. Those runs were made before the 30 s rule was enforced.
- **Conclusion:** the effect is negligible for the comparison. The only code difference between `dev80_hfx1` and this run that can affect Baseline/PlanPool/V1 is this enforcement. Their prompts are byte-identical (test B).

## 5. Case studies (Appendix D format, real traces)

`CASE_STUDY_planpool_fixed.md` gives each episode in the Appendix D format:

- the initial ranked pool (Q0…Qk);
- a Step | Pool action | Outcome table;
- the final pool;
- the final SQL;
- a takeaway.

The episodes:

- **crypto_4 (correct):** generate → next → next (non-informative `labeled(...)`) → **pool_add(Q2)** at rank 1 → next → correct voluntary submit with 8 budget left. This is the paper's adaptation pattern.
- **archeology_4 (wrong):**
  - three invalid pool_drop calls on answered items;
  - schema-confirmation questions crowd out the one question that mattered;
  - the clarified formula is obtained and then not used in the final SQL.
- **crypto_3 (wrong):** the formula is withheld (`labeled`) until a re-asked question names fields, which arrives with 1.4 budget left.
- **vaccine_4 (wrong here, correct in the smoke test):** an example of run-to-run variance.
- **archeology_9 (wrong):** a 47-resubmission bounce loop that ends at max_turns.

## 6. Patience = 14: verified effect and plan

**Budget effect:**

- **Formula, checked on all 80 records:** `total = 3 + 3 + 2·n_amb + patience`. With patience 14, every task gets exactly +8 units: totals 22–32 (mean 26.85) instead of 14–24 (mean 18.85). The patience=6 totals match the recorded ones on 80/80 tasks.
- **Expected effect on turns:** about 1 budget unit per turn, so roughly +8 turns per task. Nothing else changes: action costs, prompts and max_turns are unchanged.
- **Risk of hitting the 60-turn cap:** free pool actions and 0.2-cost bounces let episodes run up to 24 turns beyond their budget at patience 6. At patience 14, the long tail (and bounce loops like archeology_9) can reach the 60-turn cap. The cap stays at 60, and every task that hits it will be reported.

**Configuration:**

- `run_batch.sh` now has a `PATIENCE` setting (default 6), committed locally as `f679b3c` and not pushed. It changes only `--user_patience_budget` and `config.txt`.
- Agent code is unchanged: tree `5742a98`.

**Launch command:**

```
MAX_USD=16 SPLIT=dev PATIENCE=14 HARNESS_FIXES=1 METHODS="baseline planpool planpool_fixed planpool_v1" \
  CODE_TAG=planpool-fixed-v1 CODE_TREE=5742a98358b89800351cfef9345ec645e2abc902 \
  caffeinate -i -m bash run_with_budget.sh dev80_p14
```

**Experiment matrix and how each p=14 run is paired:**

| method | p=6 reference | code differences vs reference | p=14 run |
|---|---|---|---|
| Baseline | dev80_hfx1 | 30 s SQL timeout enforcement only; prompt byte-identical | dev80_p14 |
| PlanPool | dev80_hfx1 | same | dev80_p14 |
| PlanPool-V1 | dev80_hfx1 | same | dev80_p14 |
| PlanPool-Fixed | dev80_pfix1 | none | dev80_p14 |

**Cost estimate (corrected):**

| | list price | billed |
|---|---|---|
| p=6, measured, 4 methods × 80 | $8.86 ($0.028 per task) | $8.76 |
| p=14 (×1.3–1.6) | **$11.5–14.2** | about $11–14 |

- **Guard setting:** the guard stops at max(key usage, list estimate). `MAX_USD=16` gives a stop at $15.80, which covers the high end.
- **Runtime:** 60–120 min with 4 methods in parallel (dev80_hfx1 took 37 min for 3 methods; today's API ran about 2× slower per turn).
- **Credit:** the account balance is **$7.55**. It needs **at least $8.50 more, $10 recommended**, before launching. Launching now would stop partway, at about 55% of the tasks, and break the pairing.

**Budget-aware strategy:** no code for it exists in this repository; only design notes in `docs/` mention budget. It is kept out of PlanPool-Fixed and out of this matrix. Once it exists, it should be its own `--method` with its own p=6 and p=14 runs on the same tree.
