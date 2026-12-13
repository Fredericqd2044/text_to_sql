# dev80_v1: Baseline vs PLANPOOL vs PLANPOOL-V1 on all 80 dev tasks

## Run
- **Code and settings:** code `planpool-opt-v1` (d33c376); Baseline and PLANPOOL prompts are byte-identical to the frozen originals. Settings are identical to the pilots: Qwen3.5-9B agent with thinking off, gpt-6-luna user simulator, patience 6, max_turns 60, 4 threads.
- **Timing:** started 22:43 UTC, about 56 min wall clock.
- **Completeness:** no guard stop, no API errors, 0 leaks; all 240 runs finished.
- **Cost:** **$4.76 billed** (list price $5.36), under the $8.00 stop and $12.00 cap.
- **Frozen inputs:** category files and analysis code were verified by hash before launch and before analysis. Full automatic output: `ANALYSIS_AUTO.md`. Per-run CSVs: `per_sample.csv`, `failure_taxonomy.csv`, `final_sql_diagnosis.csv`.

## 1. Execution accuracy (official evaluator)
| subset | n | Baseline | PLANPOOL | V1 |
|---|---|---|---|---|
| **all** | 80 | 6 (7.5%) [3–15] | 4 (5.0%) [2–12] | **9 (11.3%)** [6–20] |
| all, GT-evaluable | 76 | 7.9% | 5.3% | 11.8% |
| clean (no broken, defective or time-dependent references) | 74 | 8.1% | 5.4% | 12.2% |
| pilot10 | 10 | 2 (20%) | 2 (20%) | 2 (20%) |
| **rest70 (previously unused)** | 70 | 4 (5.7%) [2–14] | 2 (2.9%) [1–10] | **7 (10.0%)** [5–19] |

Brackets are 95% Wilson intervals.

## 2. Paired tests (all 80; rest70 identical in direction)
| comparison | A✓B✗ | B✓A✗ | diff [95% paired bootstrap] | exact McNemar p |
|---|---|---|---|---|
| PLANPOOL vs Baseline | 2 | 4 | −2.5 pp [−8.7, +3.7] | 0.69 |
| V1 vs Baseline | 6 | 3 | +3.8 pp [−3.7, +11.3] | 0.51 |
| V1 vs PLANPOOL | 6 | 1 | +6.2 pp [0.0, +12.5] | 0.125 |

- **Result:** no difference is significant at α=0.05, and no multiple-comparison correction was applied. Only 11 of 80 tasks are discordant (some method succeeds and another fails); 67 fail under all three methods. With so few discordant pairs, only very large effects could be detected.
- **Direction:** V1 ≥ Baseline > PLANPOOL in every subset. This replicates the pilot direction (PLANPOOL v3 < V1) on the 70 unused tasks, but it is not established statistically.
- **Pilot tasks:** across three runs (v2, v3, dev80) the 10 pilot tasks were stable. crypto_4 and vaccine_6 are solved by all methods except one PLANPOOL v3 run; museum_8 was solved once. The pilot tasks are easier than the rest (20% vs 3–10%).

## 3. Process metrics (all 80)
| metric | Baseline | PLANPOOL | V1 |
|---|---|---|---|
| ambiguity recall [95% CI] | 0.355 [0.30–0.41] | 0.458 [0.40–0.52] | **0.567 [0.51–0.63]** |
| questions answered per task | 2.1 | 2.4 | 3.3 |
| runs that tried the disabled `ask` | – | **73 / 80** | **0** |
| `pool_add` (duplicates) / `pool_drop` | – | 14 (0) / 4 | 45 (4) / 4 |
| non-informative answers (`labeled()`) | 6 | 6 | 12 |
| execute calls per task | 3.4 | 2.8 | **0.8** |
| SQL errors during episode: schema / other | 39 / 15 | 36 / 20 | 7 / 8 |
| shell-quote-mangled SQL | 26 | 30 | **0** |
| first submit correct | 3 | 3 | **7** |
| submits per run | 2.49 | 2.46 | 2.35 |
| budget exhausted (forced submit) | 76 | 77 | 73 |
| no submission | 1 | 3 | 1 |
| mean turns | 17.9 | 19.9 | 18.6 |
| agent tokens in / out (M) | 16.9 / 0.81 | 18.8 / 0.69 | 18.9 / 0.64 |
| user-sim tokens in / out (M) | 1.28 / 0.06 | 1.48 / 0.05 | 2.00 / 0.07 |
| actual cost (billed $4.76, apportioned) | $1.47 | $1.61 | $1.67 |
| actual cost per task | $0.018 | $0.020 | $0.021 |

The recall ordering V1 > PLANPOOL > Baseline holds on all 80 and on rest70 (0.567 / 0.453 / 0.370), with non-overlapping CIs between V1 and Baseline.

## 4. Pre-registered hypotheses
- **H1 (more benefit on highly ambiguous tasks): not supported.**
  - High (≥4 ambiguities, n=37): Baseline 2, PLANPOOL 1, V1 2.
  - Mid (n=29): 4, 1, 5.
  - Low (n=14): 0, 2, 2.
  - 34 of 37 high-ambiguity tasks fail under every method (floor effect). The only positive clarification gain is on *low*-ambiguity tasks (+14 pp, CI [0, 36]).
- **H2 (more benefit when formulas must be obtained): not supported, reversed.**
  - 0–1 formula items: 2, 2, **5** (V1 +11 pp [−4, +26]).
  - 2 items: 3, 2, 4.
  - ≥3 items: 1, 0, 0 (28 of 29 all-fail).
  - V1's gains come from tasks with few formulas. Tasks requiring several exact formulas are unsolved by every method.
- **H3 (complex SQL is non-discriminative): supported.**
  - Complex SQL: 31 of 32 all-fail; 0 / 0 / 1 solved.
  - V1's largest gain is on medium-complexity SQL: 3 / 1 / **6** of 25 (+12 pp [−4, +28]).
- **H4 (recurring V2-addressable pattern): partially supported.** 23% (Baseline), 33% (PLANPOOL) and 23% (V1) of failures show at least one of the three V2 targets:

  | V2 target | Baseline | PLANPOOL | V1 |
  |---|---|---|---|
  | lost clarified fact | 8% | 13% | 7% |
  | wrong output-column count | 14% | 17% | 7% |
  | empty result | 1% | 5% | 8% |

  This is a recurring minority pattern, not the dominant one. It is an upper bound on what V2 could fix, and the lexical lost-fact proxy undercounts structural losses (joins, invented filters).

All subgroup analyses are exploratory; cells have n=14–37 and every interval includes 0.

## 5. Failure analysis (primary cause, failed runs; all 80)
| cause | Baseline | PLANPOOL | V1 |
|---|---|---|---|
| final SQL does not execute: schema grounding | 12 | 4 | 14 |
| final SQL does not execute: syntax/runtime | 17 | 18 | 16 |
| ambiguity resolution: never asked | 10 | 0 | 3 |
| ambiguity resolution: asked, still unresolved | 31 | 42 | 30 |
| SQL generation: clarified fact not used | 2 | 6 | 1 |
| SQL generation: all resolved, wrong result | 1 | 3 | 6 |
| budget exhaustion (no submission) | 1 | 3 | 1 |
| tool usage (gate-blocked) | 0 | 0 | 0 |

Final-SQL shape vs reference:

| final-SQL shape vs reference | Baseline | PLANPOOL | V1 |
|---|---|---|---|
| wrong row count | 14 | 18 | 12 |
| wrong values, right shape | 17 | 14 | 16 |
| wrong output-column count | 10 | 13 | 5 |
| empty result | 1 | 4 | 6 |
| right rows, wrong order | 2 | 2 | 1 |

Key observations:
1. **The budget is binding for almost every run.** 73–77 of 80 runs per method end in a forced submit, at about 2.4 submits per run. Agents use the budget on exploration, questions and wrong submits, then submit whatever they have.
2. **36–40% of final submissions do not execute** (Baseline 29, PLANPOOL 22, V1 30). Most of these are submitted after the budget runs out: a broken query that was never fixed. This is the largest single block of failures, and it is not a clarification problem.
3. **"Asked, still unresolved" is the largest category,** but it depends on the encoder-based recall proxy. Recall below 1 is nearly universal, so this category also absorbs runs that failed for SQL reasons.
4. **V1-specific trade-offs, consistent with the pilot:**
   - V1 rarely executes test queries (0.8 per task against 2.8–3.4). It has the fewest in-episode SQL errors but the most empty results (6) and the most schema-grounding errors in final SQL (14), because it submits untested SQL.
   - Its quote fix (0 mangled strings) and better first-submit accuracy (7 against 3) are real gains.
5. **Original PLANPOOL is hurt by the prompt conflict.** 73 of 80 runs tried the disabled `ask`, wasting turns. It has the most budget-exhaustion cases (3) and the most lost clarified facts (6).

## 6. Evaluation artifacts (official scoring unchanged)
- **5 failed runs return the reference rows as a multiset:**
  - vaccine_1 (Baseline, PLANPOOL): both results are empty because the reference SQL depends on today's date. This is a known dataset issue, not an agent near miss.
  - disaster_6 (PLANPOOL, V1) and gaming_4 (Baseline): missing or wrong `ORDER BY` on order-sensitive tasks. These are genuine errors on a non-critical sort requirement, not evaluator noise.
  - No case of the float tie-order artifact seen in pilot10_v2 (disaster_10).
- **Reference-side issues:** insider_1, vaccine_1 and vaccine_2 (reference fails its own evaluator), disaster_9 (question duplicated from disaster_10), and vaccine_7 and vaccine_9 (time-dependent). All are failed by all methods. Excluding them changes no conclusion (8.1 / 5.4 / 12.2%).
- **Order sensitivity:** 47 of 80 tasks are order-sensitive; ordering errors cost 1–2 runs per method.
- **Single-row-result tasks:** all 7 are failed by every method. They are non-discriminative at this capability level.

## 7. Conclusions
1. **The pilot findings generalize in direction, not in strength.**
   - V1 fixes the PLANPOOL protocol conflict (73/80 → 0/80 `ask` attempts).
   - V1 gives the highest recall (0.57 vs 0.46 vs 0.36, significant against Baseline by CI) and the best accuracy (11.3% vs 5.0% vs 7.5%).
   - The accuracy differences are not statistically significant. Original PLANPOOL does not beat Baseline on this setup.
2. **The benchmark is mostly non-discriminative for a 9B agent.** 67 of 80 tasks fail under every method. Highly ambiguous, multi-formula and complex-SQL tasks sit at the floor. This is why better clarification shows up in recall but barely in accuracy. The pre-registered hypothesis that gains concentrate on highly ambiguous or formula-heavy tasks is not supported. The observed gains are on low-to-medium-difficulty tasks.
3. **The main bottleneck is producing executable, verified SQL within the budget,** not asking. The V2 evidence ledger targets a real but minority pattern (about 23% of V1 failures at most). The larger gaps are:
   - final SQL that doesn't execute (about 38% of failures);
   - budget exhaustion with forced submits;
   - V1's lack of test execution.

   These match the shared general fixes, plus a budget or verification component, more than the ledger alone.
4. **Statistical power:** detecting a 5-pp difference at this base rate would need several hundred paired tasks or repeated seeds. The 220 test tasks alone would also be underpowered for differences of this size.

## Not done (as instructed)
V2 is not implemented, no shared fixes were made, no test-split access, and no additional paid runs.
