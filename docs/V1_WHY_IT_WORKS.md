just give # Why PlanPool-V1 works best: a line-by-line reading of the comparison table

**Setup (identical for all four methods).**
- Mini-Interact (SQLite), agent qwen3.5-9b with thinking off, user simulator gpt-6-luna (encoder_decoder v2).
- Patience 6, max_turns 60, harness fixes F1–F5 on.
- Dev: 80 questions. Test: 220 questions.

**Data sources.**
- Baseline, PlanPool and V1: `runs/{dev/dev80_hfx1, test/test220_hfx1}`.
- PlanPool-Fixed: `runs/{dev/dev80_pfix1, test/test220_pfix1}`.

**How the numbers were computed.**
- Accuracy uses the official evaluator labels. On the test split, nothing below uses the reference SQL.
- Every behavioural count comes from the agent's own trace.
- Script: `docs/v1table.py`.

**What V1 is.**
- V1 changes only the prompt; tools, costs, POPTOP ranking, the submission gate, the budget and the models are byte-identical to PlanPool (`tests/test_planpool_v1.py`).
- The prompt changes are:
  - the `ask()` documentation, tips and demo are replaced by pool equivalents;
  - the pool is built early;
  - questions target formulas, definitions, thresholds, filters, grouping and outputs;
  - `pool_add` is used on vague answers;
  - `pool_drop` and `pool_view` get guidance.

  See `docs/planpool_v1_prompt.diff`.

## The table

| # | Metric | Split | Baseline | PlanPool | PlanPool-Fixed | **V1** |
|---|---|---|---|---|---|---|
| 1 | Execution accuracy (EX) | dev | 10/80 (12.5%) | 11/80 (13.8%) | 7/80 (8.8%) | **11/80 (13.8%)** |
| | | test | 32/220 (14.5%) | 29/220 (13.2%) | 38/220 (17.3%) | **47/220 (21.4%)** |
| 2 | Ambiguity recall (AR) | dev | 0.269 | 0.450 | 0.460 | **0.546** |
| | | test | 0.309 | 0.425 | 0.448 | **0.589** |
| 3 | Tasks with every ambiguity resolved | dev | 1% | 11% | 5% | 10% |
| | | test | 4% | 5% | 6% | **15%** |
| 4 | Questions answered per task | dev | 1.30 | 2.14 | 2.23 | **3.25** |
| | | test | 1.88 | 2.03 | 2.20 | **3.44** |
| 5 | Step of first `pool_generate` | dev | – | 11.6 | 11.5 | **10.9** |
| | | test | – | 10.0 | 9.3 | **7.8** |
| 6 | `pool_add` per task | dev | – | 0.14 | 0.36 | **0.85** |
| | | test | – | 0.09 | 0.30 | **0.66** |
| 7 | `pool_drop` (total) | dev | – | 0 | 5 | 9 |
| | | test | – | 2 | 10 | 11 |
| 8 | Runs that tried the disabled `ask()` | dev | – | 60 (75%) | 0 | **0** |
| | | test | – | 196 (89%) | 0 | **0** |
| 9 | Pool-tool errors (total) | dev | – | 6 | 24 | 4 |
| | | test | – | 38 | 39 | **22** |
| 10 | `execute` calls per task | dev | 5.0 | 4.3 | 3.3 | 3.7 |
| | | test | 5.0 | 5.0 | 4.9 | **2.9** |
| 11 | SQL errors per task (execute + submit) | dev | 1.56 | 1.70 | 3.40 | **0.91** |
| | | test | 2.80 | 3.27 | 3.14 | **2.12** |
| 12 | Shell-quote-mangled SQL (total) | dev | 18 | 22 | 56 | **0** |
| | | test | 186 | 154 | 179 | **0** |
| 13 | Forced submits (budget ran out) | dev | 90% | 88% | 90% | 90% |
| | | test | 87% | 89% | 85% | **80%** |
| 14 | EX among voluntary submits | dev | 8/8 | 10/10 | 7/8 | 8/8 |
| | | test | 28/28 | 22/24 | 34/34 | **44/44** |
| 15 | EX among forced submits | dev | 2/72 | 1/70 | 0/72 | 3/72 |
| | | test | 4/192 | 7/196 | 4/186 | 3/176 |
| 16 | EX when AR = 1 | dev | 0/1 | 1/9 | 1/4 | 2/8 |
| | | test | 0/9 | 1/12 | 3/13 | **8/33** |
| 17 | EX when AR < 1 | dev | 10/79 | 10/71 | 6/76 | 9/72 |
| | | test | 32/211 | 28/208 | 35/207 | 39/187 |
| 18 | No submission or hit max_turns | dev | 1 | 3 | 1 | 4 |
| | | test | 0 | 6 | 7 | 2 |
| 19 | Mean turns | dev | 20.1 | 22.3 | 21.9 | 21.5 |
| | | test | 17.9 | 21.4 | 20.2 | 18.4 |
| 20 | Agent output tokens per task | dev | 11.7k | 10.8k | 11.2k | **9.2k** |
| | | test | 10.6k | 10.7k | 9.2k | 9.4k |
| 21 | Cost (list price, whole split) | dev | $1.94 | $2.22 | $2.44 | $2.25 |
| | | test | $5.16 | $6.20 | $5.89 | $5.94 |

**Paired tests (V1 minus other method, same questions).**
- EX: exact McNemar test, with a 95% paired bootstrap interval.
- AR: sign test, with a 95% paired bootstrap interval.

| V1 vs | Split | ΔEX [95% CI] | V1-only / other-only | McNemar p | ΔAR [95% CI] | AR sign test p |
|---|---|---|---|---|---|---|
| Baseline | dev | +1.2 pp [−6.2, +8.8] | 5 / 4 | 1.000 | +0.277 [+0.205, +0.349] | <0.001 |
| PlanPool | dev | +0.0 pp [−7.5, +7.5] | 5 / 5 | 1.000 | +0.095 [+0.031, +0.161] | 0.005 |
| PlanPool-Fixed | dev | +5.0 pp [−3.8, +13.8] | 9 / 5 | 0.424 | +0.085 [+0.030, +0.142] | 0.020 |
| Baseline | test | **+6.8 pp [+2.3, +11.4]** | 22 / 7 | **0.008** | +0.280 [+0.239, +0.321] | <0.001 |
| PlanPool | test | **+8.2 pp [+2.7, +13.6]** | 29 / 11 | **0.006** | +0.165 [+0.127, +0.202] | <0.001 |
| PlanPool-Fixed | test | +4.1 pp [−0.9, +9.1] | 21 / 12 | 0.163 | +0.141 [+0.098, +0.185] | <0.001 |

## Line by line

**1. Execution accuracy.**
- V1 is best or tied on both splits.
- On dev it ties PlanPool at 11/80; with 80 questions no difference is detectable (all p ≈ 1).
- On test (220 questions) V1 reaches 21.4%. That is significantly above Baseline (+6.8 pp, p = 0.008) and PlanPool (+8.2 pp, p = 0.006).
- It is above PlanPool-Fixed (+4.1 pp), but that gap is not significant (p = 0.16).
- *Read as:* V1's accuracy advantage is real on the larger, held-out split. On dev it is invisible because of sample size.

**2. Ambiguity recall.**
- This is V1's most consistent win.
- It is highest on both splits, and every paired AR difference is significant: 6 of 6 comparisons have p ≤ 0.02.
- On test, V1 resolves 0.589 of the annotated ambiguities, against 0.425 for PlanPool, which uses the same tools.
- Because the tools are identical, this gain comes from the prompt alone.

**3. Tasks with every ambiguity resolved.**
- On test, V1 fully resolves 15% of tasks. The other methods manage 4–6%.
- That is 33 tasks, against 9–13. Line 16 shows these are the tasks where success is most likely.

**4. Questions answered per task.**
- V1 asks about 1.2–1.4 more questions per task than PlanPool, roughly 3.3–3.4 against 2.0–2.1.
- More answered questions is the direct cause of line 2.
- In the paper's terms, V1 actually uses the pool as a plan: it puts several targeted questions in it and works through them.
- PlanPool's pools are small and mostly left unchanged.

**5. Step of the first `pool_generate`.**
- V1 builds its pool earlier, at step 7.8 against 10.0 on test.
- This follows the V1 tip to explore briefly and then build the pool before exploratory SQL.
- Starting earlier leaves more of the 18-point budget for asking (2 per `pool_next`) and less for SQL probing.

**6–7. `pool_add` and `pool_drop`.**
- V1 adds follow-up questions 7× as often as PlanPool on test (0.66 per task against 0.09). It also drops items that are no longer needed.
- This is the mechanism for turning a vague answer ("just the strongest few") into an exact requirement ("top 3, descending"), as the V1 demo shows.
- Without adds, a vague answer stays vague and the ambiguity counts as unresolved.

**8. Runs that tried the disabled `ask()`.**
- This is the clearest failure of the reproduced PlanPool prompt.
- 89% of PlanPool test runs (196/220; 251 attempts in total) still called `ask()`, which the method masks.
- The reason is that the inherited prompt still documents `ask()` and repeats "ASK CLARIFYING QUESTIONS" twice.
- Each attempt is rejected, costs a turn and is charged the wrong-format cost.
- V1 removed `ask()` from the prompt, and PlanPool-Fixed blocks it in the harness. Both reach 0.

**9. Pool-tool errors.**
- V1 makes the fewest malformed pool calls on test (22, against 38–39).
- Its demo shows complete, valid JSON for `pool_generate` and `pool_add`, so the agent copies a working format.

**10. `execute` calls per task.**
- On test, V1 runs 2.9 exploratory queries per task; the other methods run about 5.
- V1 spends its turns on clarification instead of trial-and-error SQL. Each query costs 1, so this is budget saved.

**11. SQL errors per task.**
- V1 has the fewest SQL errors on both splits: 0.91 on dev and 2.12 on test, against 1.6–3.4 for the others.
- Line 12 explains most of the gap.

**12. Shell-quote-mangled SQL.** V1 has zero; every other method has 150–190 on test.
- The original prompt shows SQL wrapped in single quotes, for example `execute('SELECT ... ')`. When the SQL contains a string literal, the agent escapes it shell-style (`'\''artkey'\''`), which SQLite cannot parse.
- The V1 demo wraps SQL in double quotes (`execute("SELECT ... WHERE o.LunarStage = 'Full' ...")`), so literals pass through untouched.
- This is a side effect of the rewritten demo, not something it was designed to do, but it removes a whole error class.
- PlanPool-Fixed tried to repair this downstream, with its dry-run bounce, instead of avoiding it, and it still produced 179.

**13. Forced submits.**
- Most runs, for every method, end with the budget exhausted and a forced submit; that is the floor effect of patience 6.
- V1 has the lowest rate on test (80%, against 85–89%). It finishes on its own more often.

**14. EX among voluntary submits.**
- When an agent submits voluntarily, the answer is almost always right, because a wrong submission does not end the episode.
- So accuracy is mostly how many tasks a method solves before the budget runs out.
- V1 solves 44 test tasks this way, against 22 for PlanPool and 28 for Baseline.
- This line is where V1's accuracy lead actually comes from.

**15. EX among forced submits.**
- Forced submissions almost never succeed: 3–7 of about 180–200 for every method.
- So nothing can be gained once the budget is gone, and saving budget (lines 5, 8, 10, 12) matters.

**16–17. EX by whether all ambiguities were resolved.**
- On test, V1 succeeds on 8 of its 33 fully resolved tasks (24%), and on 39 of 187 otherwise (21%).
- Full resolution helps only modestly. Many fully clarified tasks still fail at the SQL-writing step (the 9B agent's ability to build the SQL is the limit).
- So higher recall (line 2) is necessary but not sufficient. V1 wins on accuracy because it gets higher recall *and* wastes less budget (lines 8, 10, 12), which leaves more tasks solved in time (line 14).

**18. No submission or hit max_turns.**
- On test V1 has only 2 such tasks, against 6–7 for PlanPool and PlanPool-Fixed.
- On dev it has 4, against 1–3; the dev sample is small.
- The pool methods' stalls come mostly from repeated rejected or bounced actions (lines 8, 9, 12).

**19. Mean turns.**
- V1 uses fewer turns than PlanPool (18.4 against 21.4 on test) despite asking more questions.
- Its turns are spent on useful actions instead of rejected ones.

**20. Agent output tokens.**
- V1 writes the least, or nearly the least, per task (9.2–9.4k).
- The rewritten demo has short thoughts, against the long enumerated reasoning in the original demo.

**21. Cost.**
- V1 costs about the same as the other pool methods: $5.94 on test, against $5.89–6.20.
- It is about 15% more than Baseline, mostly from the extra user-simulator calls (line 4).
- The accuracy and recall gains come at no extra cost relative to PlanPool.

## Summary: why V1 works

1. **It follows the method it is meant to implement.**
   - The PlanPool prompt still advertises `ask()`, so 89% of runs fight the harness.
   - V1's prompt describes only the pool, so the agent plans, asks, follows up and drops items as PlanPool intends (lines 4–8).
2. **It asks more, and better, questions.**
   - Earlier pool creation, targeted formula/threshold/output questions and `pool_add` follow-ups raise recall from 0.43 to 0.59 on test (lines 2–6).
3. **It wastes less budget.**
   - Zero rejected `ask()` calls, zero quote-mangled SQL, fewer exploratory queries and fewer SQL errors (lines 8–12).
   - Under patience 6 almost every saved point goes to solving the task before the budget forces a submit (lines 13–15).
4. **Accuracy follows from 2 and 3 together, not from recall alone.**
   - Full recall only modestly raises the chance of success (lines 16–17).
   - The test gain over Baseline and PlanPool (+6.8 and +8.2 pp, p < 0.01) is the combined effect.

**Caveats.**
- On dev (n = 80) V1's accuracy is no better than PlanPool's. Only the recall advantage replicates across both splits.
- The gain over PlanPool-Fixed is not significant on either split for accuracy. It is significant for recall.
- Some V1 gains (line 12) are side effects of the rewritten demo, not of the planning instructions themselves. Attributing the gain to specific prompt components would need an ablation, which was not run.
- The PlanPool test run was resumed after a stall, with a 30 s SQL timeout added mid-run (see `test220_hfx1/config.txt`). Baseline and V1 ran without that timeout.
- Recall is the encoder's proxy label, not a human judgement.
