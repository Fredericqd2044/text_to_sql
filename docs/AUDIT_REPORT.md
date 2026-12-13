# Implementation audit: is the low accuracy implementation-induced? (dev80_v1, 240 trajectories)

## Scope and method
- **Code compared:** code at tag `planpool-opt-v1` against upstream BIRD-Interact commit `a0c1eed` (`git diff a0c1eed planpool-opt-v1`) and the official run scripts and READMEs.
- **Offline replays over all 240 traces** (4,512 turns, 1,134 execute/submit actions):
  - re-parsing every raw model response;
  - recomputing budgets;
  - re-extracting and re-executing every SQL statement;
  - re-running the official evaluator on every final submission against fresh template databases;
  - comparing our SQL extraction with the original Mini-Interact extraction;
  - testing the evaluator's normalization.
- **Constraints:** no code changes, no API calls, no test-split access. Replay scripts are in the session scratchpad: `audit_replay.py`, `audit2.py`, `audit3.py`.

## Verdict
No implementation or infrastructure defect explains the low accuracy.
- The evaluator reproduces **240/240** logged outcomes.
- Parsing reproduces the stored action in **4,512/4,512** turns.
- Our SQL extraction is never worse than upstream's and repairs **166** queries the original Mini-Interact code would have corrupted.
- Budget, termination, knowledge masking and API settings behave as specified.
- A tolerant re-parse of every failed query changes **0** task outcomes.
- **One confirmed issue is ours:** the prompt conflict in the PLANPOOL reproduction (C1). It affects PLANPOOL only and is fixed in V1.
- **One minor parser limitation** affects 12 runs and changes no outcome (C2).

---

## A. Verified correct, with evidence

| # | Area | Check | Result |
|---|---|---|---|
| A1 | Budget accounting | Replayed every action against `ACTION_COSTS` (main.py:86-98), plus PLANPOOL costs (`pool_next` 2, other pool operations 0, rejected or invalid actions 0.2) | **0 discrepancies.** 10 apparent mismatches came from my replay misreading the 0.2 charge for "no pending pool items"; the harness was right |
| A2 | Budget formula | `calculate_initial_budget` (main.py:105-129) = 3 + 3 + 2·(critical + knowledge ambiguities) + patience | Identical to upstream; patience 6 = official default (`run_batch_mini_interact_experiments.sh:18`, `bird_interact_agent/README.md:41`) |
| A3 | Forced submit and termination | main.py:672-683 (non-submit after depletion ends the task); main.py:996-1001 (a forced submit is final) | Upstream code, unchanged. 0 actions logged after task end. 0 runs hit max_turns (60) |
| A4 | Response parsing | `parse_agent_response` (prompt_utils.py:68) re-applied to all 4,512 raw responses | **0 mismatches** with the stored action. 372 responses contained more than one `<action>`; the first is taken, as upstream |
| A5 | SQL extraction | Our `parse_action_arg` (action_handler_sqlite.py:29, ported verbatim from the official full agent) vs the original Mini-Interact `strip("'\"")` (main.py:691, action_handler_sqlite.py:186) | Results differ for 242 of 1,134 queries. Upstream extraction errors where ours runs: **166**. Ours errors where upstream runs: **0**. Both error: 73 |
| A6 | Evaluator | Re-ran `test_case_default` (test_utils.py:366) on every final submission, each on a fresh template DB | **0 / 240 disagreements** with the logged success flags. Evaluator code is upstream and unmodified |
| A7 | Evaluator normalization | `remove_round` / `remove_distinct` applied to all 411 executable submissions | Breaks **0** valid predictions. It changes the reference result on 26 tasks, but applies symmetrically to both sides (see L5) |
| A8 | DB selection and isolation | `_resolve_sqlite_db_path`; reset from `<db>_template.sqlite` before every submit (action_handler_sqlite.py:344); private DB copies per method | Correct. Reference SQL executes on all databases. Template hashes are verified before every run |
| A9 | Knowledge masking | `_filter_knowledge_for_agent` (action_handler_sqlite.py:526) | 27 lookups of deleted (masked) knowledge correctly returned "not found". **0 leaks** |
| A10 | Conversation history | `get_full_interaction_prompt` (sample_status.py:52) appends thought, action and the full observation for every turn | Nothing is dropped. Maximum prompt is 33k tokens; no provider truncation or errors |
| A11 | Simulator inputs | `build_user_encoder_prompt` / `build_user_decoder_prompt` (prompt_utils.py:158-217) receive the question, ambiguity JSON, reference SQL segments and schema | Correct and upstream. 628 encoder and 628 decoder calls; 0 empty responses, 0 hit the token cap |
| A12 | API configuration | call_api_batch.py:205-230 | Agent: temperature 0, top_p 1, stop `Observation:`, max_tokens 6000, `reasoning.enabled=false`. Reasoning content was empty in **all 4,512** agent calls. The gpt-6-luna simulator can't take a temperature. 0 API errors |
| A13 | Prompt vs upstream | Baseline prompt is byte-identical to upstream (test suite). Costs stated in the prompt match `ACTION_COSTS`. SQLite is named; no PostgreSQL mentions | Correct |

## B. Confirmed issues

### C1. PLANPOOL reproduction: the prompt contradicts the masked `ask` (ours; PLANPOOL arm only)
- **Code:**
  - `prompt_utils.py:55-56` builds the PLANPOOL prompt from the upstream base prompt, which still documents `ask()` and says "ASK CLARIFYING QUESTIONS… ONE QUESTION AT A TIME" twice.
  - The harness then rejects `ask` (`planpool.precheck`, main.py:686-697, 0.2 charge).
- **Evidence:** in dev80_v1, **73/80** PLANPOOL runs tried `ask`, for **86** rejected actions in total.
- **Effect:** wasted turns and budget, and a delayed first pool (turn 10.6).
- **Severity:** medium, for the PLANPOOL arm only. It doesn't affect Baseline.
- **Status:** fixed in V1 (0/80 attempts). V1 beats PLANPOOL by 6 tasks against 1 on the same tasks (p=0.125).
- **For the paper comparison:** our "original PLANPOOL" numbers are a lower bound, because they include this conflict. The paper does not specify its base prompt.

### C2. Strict SQL-string parsing leaves shell-style escape residue (shared; minor)
- **Code:** action_handler_sqlite.py:29-53. `ast.literal_eval` fails when a single-quoted argument has raw newlines. The fallback `strip_outer_quotes` then leaves escape sequences such as `'\''`.
- **Example** (baseline museum_1, turn 6):
  - raw: `submit('SELECT … THEN '\''Monetary High-Value'\'' …')`
  - executed: `… THEN '\''Monetary High-Value'\'' …`
  - result: `unrecognized token: "\"`
- **Evidence:** 15 errors in **12 runs**:
  - Baseline 6: crypto_1, crypto_10, disaster_6, disaster_9, museum_5, museum_7
  - PLANPOOL 5: alien_4, alien_9, archeology_7, disaster_10, museum_3
  - V1 1: insider_1

  These wasted 22 / 16 / 1 budget points respectively. A tolerant re-parse repairs 21 failing execute/submit statements, but **no final or earlier submission would pass the evaluator** (0 outcome flips).
- **Severity:** low. The root cause is the model emitting shell-escaped SQL, encouraged by the upstream demo (L1). The wasted budget may have changed later turns in those 12 runs; that can't be measured without a rerun.
- **Comparability confound:** V1's demo uses a double-quoted `submit("…")` with plain inner single quotes. This likely explains V1's 0 mangled strings against 26-30 for the other methods, so part of V1's advantage is a quoting effect, not a clarification effect.

## C. Benchmark limitations (upstream design, not our code)

| # | Limitation | Evidence | Affected |
|---|---|---|---|
| L1 | The upstream demo shows `submit('… o.LunarStage = 'Full' …')`, an invalid string literal with unescaped inner quotes | Baseline prompt demo | Encourages the quoting errors in C2 |
| L2 | No clear query in the Mini-Interact data. The simulator's "original clear question" falls back to the ambiguous question (prompt_utils.py:193, upstream) | All records lack `query` | All tasks. Answers rely on reference SQL segments only, so some are vague |
| L3 | The simulator decoder sometimes echoes the encoder label (`<s>labeled("…")</s>`) instead of answering | 24 of 628 answers (4%) | Simulator-model failure (gpt-6-luna) |
| L4 | Tight budget. The budget formula is official, but ≥3 wrong submits (3 each) or a few explorations exhaust it | Forced submit in 73-77 of 80 runs per method | Nearly all runs. This is benchmark difficulty, not a bug |
| L5 | Evaluator strictness: ROUND and DISTINCT are stripped (changes reference results on 26 tasks, symmetrically); exact list comparison when `order` is set (47 tasks); empty results always fail; values compared at 2 decimals | test_utils.py:224-255, 366 | Ordering errors cost 1-2 runs per method; no unfair verdict found |
| L6 | Reference SQL that depends on today's date, or a defective task | insider_1, vaccine_1, vaccine_2 (fail their own evaluator); vaccine_7, vaccine_9 (date-dependent); disaster_9 (duplicated question) | 6 tasks; all methods fail them |
| L7 | `get_knowledge_definition` needs exact names | 187 of 1,688 lookups (11%) used names not in the KB | Model guessing; the tool is brittle upstream |
| L8 | OpenRouter provider not pinned; simulator temperature can't be set | Run-to-run variation on pilot tasks | Variance, not bias |

## D. Genuine model failures (agent mistakes in correctly executed episodes)

| Final-submission failure | Baseline | PLANPOOL | V1 |
|---|---|---|---|
| Non-existent column or table (schema grounding) | 14 | 10 | 15 |
| SQL syntax error (model-written) | 8 | 5 | 2 |
| PostgreSQL syntax in SQLite (`::json` casts, etc.) | 1 | 1 | 4 |
| Other runtime errors (aggregate misuse, `UNION`/`ORDER BY`, JSON args, datatype, truncated SQL) | 1 | 2 | 2 |
| Parser residue (C2) | 2 | 3 | 1 |
| Error message not captured by the classifier | 3 | 1 | 6 |
| **Final SQL does not execute (total)** | **29** | **22** | **30** |
| Executes, wrong result (rows, columns, values or order) | 44 | 51 | 40 |
| No submission | 1 | 3 | 1 |
| **Failed runs** | **74** | **76** | **71** |

Other model behaviours:
- **Runaway generations:** 77 agent calls hit the 6,000-token limit (Baseline 44, PLANPOOL 24, V1 9). Examples include repeated `get_knowledge_definition(...)` lines and `'"'"'` loops.
- **Hallucinated multi-action responses:** 372, where the harness correctly takes the first action.
- **Invented knowledge names:** 187 lookups.
- **Invented filters and wrong joins:** see the pilot trace analysis.

## Estimated outcome impact
| Source | Runs affected | Outcomes changed (measured) |
|---|---|---|
| C1 prompt conflict (PLANPOOL only) | 73 | Not measurable directly; the V1-vs-PLANPOOL contrast is about +5 tasks |
| C2 parser residue | 12 | 0 final outcomes. Budget effects on later turns are unknown |
| Evaluator, budget, history, simulator wiring, API | 0 defects found | 0 |

The low absolute accuracy (5-11%) comes from the agent: wrong or invented columns, wrong joins and filters, budget exhausted by wrong submits, and runaway generation. Benchmark strictness and date-dependent references add to this. The shared infrastructure does not.

## Recommendations (not implemented)
1. **C2:** make the parser tolerant of raw newlines and shell-style escapes. This is an infrastructure fix for all methods; document it and re-run Baseline under it.
2. **C1:** treat V1's prompt as the corrected PLANPOOL reproduction. Report the original-prompt PLANPOOL as an ablation.
3. **Quoting confound:** to isolate V1's clarification effect, give all methods the same quoting convention in the demo. This is a shared prompt fix.
4. **Optional checks:** pin the OpenRouter provider for Qwen to reduce variance. Run one small cross-check with the official simulator model (gemini-2.0-flash) to bound simulator-induced effects (L2, L3).
