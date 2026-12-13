# Mini-Interact official dev/test integration report

Date: 2026-12-12.
Data: the teammate-provided `mini_interact_dev.jsonl` (80) and `mini_interact_test.jsonl` (220), with official ground-truth SQL.
No paid API calls were made in this phase. The PLANPOOL and Baseline code is unchanged (`planpool-impl-v1`, commit b00b448, clean tree).

## 1. Dataset validation (`validate_splits.py` → `split_validation.json`)

| check | dev | test |
|---|---|---|
| samples / unique ids | 80 / 80 | 220 / 220 |
| databases | 8 (10 each) | 18 |
| required fields and types present | 80 | 220 |
| ids match the public 300 (fields identical except `sol_sql` and `external_knowledge`) | 80 | 220 |
| `sol_sql` non-empty, single statement | 80 | 220 |
| `test_cases` / `preprocess_sql` / `clean_up_sqls` | all empty (category = Query; the default evaluator is used) | same |
| `deleted_knowledge` ids exist in the database's knowledge base | 80 | 220 |
| `external_knowledge` ids exist in the knowledge base | 80 | 219 (planets_data_19 cites a missing id; harmless, as this field is never read by the code) |
| GT executes on SQLite | 80 | 219 (hulushows_7: `REGEXP` unsupported) |
| official evaluator accepts GT against itself | 77 | 219 |
| user-simulator SQL segmentation works on GT | 80 | 220 |

- **Database split:** dev and test share no databases and no ids. Together they cover all 300 public ids.
  - Dev: alien, archeology, crypto, disaster, gaming, insider, museum, vaccine.
  - Test: the other 18 databases.
- **Databases:** 26 required plus `sports_events`, which is unused. Every one has its template, schema, column meanings and knowledge base, and passes `PRAGMA quick_check = ok`. Hashes are in `checkpoints/db_templates.sha256`.

### Known issues (kept in the data; reported separately)

| id | split | issue | effect |
|---|---|---|---|
| insider_1, vaccine_1, vaccine_2 | dev | GT uses `date('now')` and returns no rows today; the evaluator always fails on an empty result | unsolvable |
| hulushows_7 | test | GT uses `REGEXP`, which SQLite doesn't support | unsolvable |
| disaster_9 | dev | `amb_user_query` is a verbatim copy of disaster_10's (also in the public release), while its GT asks for something else | question and GT don't match |
| vaccine_7, vaccine_9 (dev); solar_1, solar_7, solar_9, solar_11, virtual_6 (test) | both | GT depends on `date('now')` but currently returns rows | time-dependent; scored at run time |
| households_1, planets_data_19 | test | the evaluator accepts `SELECT 1` | weak tasks |

`batch_report.py` reports success on all samples and on the GT-evaluable subset. This gives dev n=76 and test n=219.

## 2. Evaluator and user-simulator compatibility
- The evaluator path is unchanged. Proof is a positive-control dry run on all 80 dev samples, in which a fake agent submits the official GT through the full pipeline (both methods, private databases):
  - 76 of 80 succeed.
  - The 3 unsolvable samples fail as expected.
  - disaster_10 also failed, but because of the disaster_9 duplicate: the fake agent submitted disaster_9's GT. Run directly, the evaluator accepts disaster_10's GT.
- **Clear question (`query`):** the new files don't have one. The user-simulator decoder falls back to `amb_user_query`, which is the official code path.
  - LiveSQLBench-Lite covers 180 of 300 by id.
  - For the other 120, LiveSQLBench-Base-Full-v1 (public, downloaded to `data/livesqlbench-full-v1/`, hash recorded) reuses the same ids for *different* tasks. Its public file has no SQL to match on.
  - **Decision:** add no `query` to either split. Dev and test are then simulated the same way, with no fuzzy matching.
  - **Caveat:** the earlier preliminary self-GT runs did include `query`, so they aren't directly comparable.
- **Agent knowledge base:** masked by `knowledge_ambiguity[].deleted_knowledge`, as before. The new `external_knowledge` field is never read by the agent code.

## 3. Leakage protection
- **Static check** (`leak_check_static.py`): builds the real turn-0 agent prompt for all 300 records × 2 methods (600 prompts).
  - It looks for the full GT, any 40-character window of the normalized GT, and the string `sol_sql`.
  - Result: **0 leaks**. A positive control (GT fragment injected into the question) was detected.
- **Runtime check** (`batch_report.py`):
  - The turn-1 prompt is checked for any 40-character GT window.
  - Later turns are checked for the full GT, unless the agent itself wrote it in an earlier response.
  - All dry runs report 0.
- The GT reaches only the user simulator (encoder and decoder, as in the official setup) and the evaluator.
- **Checksums:** `checkpoints/official_splits.sha256` covers dev, test and LiveSQLBench-Full. `run_batch.sh` refuses to run if a hash differs. Both split files are read-only.

## 4. Contamination: earlier work that overlaps the test set
| kind | dev | test |
|---|---|---|
| real agent runs (Qwen + GPT-6-luna) | alien_1 (baseline ×1) | **credit_3** (baseline ×3, PLANPOOL ×1), **polar_7** (baseline ×1, PLANPOOL ×1) |
| annotations read / references hand-written (self-GT work, including excluded and deferred tasks) | 28 | 33 (listed in `contamination_raw.json`) |

- **Annotations:** the ambiguity annotations are public in the original release, so reading them reveals nothing beyond what the public data already shows.
- **Real contamination:**
  1. The developer saw Baseline and PLANPOOL behaviour on test tasks credit_3 and polar_7.
  2. The developer has hand-written SQL for 9 test tasks.
- **No PLANPOOL change was made because of either.**
- **My self-annotated references vs. official GT:** 13 of 17 accepted.
  - Disagreeing: alien_1, alien_2, credit_3, cross_db_1.
  - So the preliminary credit_3 runs were scored against a reference that disagrees with the official GT. The preliminary self-GT results should be treated as superseded.
- **Recommendation for the final report:**
  1. Report test results on all 220 and also with the 2 agent-run test tasks removed.
  2. Optionally also report results excluding all 33 test tasks the developer inspected.
  3. State that method development used dev only.

## 5. Pipeline (`run_batch.sh`, `batch_report.py`)
- `SPLIT=dev|test|selfgt17`, with an optional `SELECTION=<id list>`. Output goes to `runs/<split>/<exp>/`.
- **Test guard:** test requires `ALLOW_TEST=1`. Every split requires that:
  - the dataset hashes and database/knowledge-base hashes match;
  - the agent code is exactly `CODE_TAG` (default `planpool-impl-v1`) with a clean tree.
- **Identical settings for both methods:**
  - agent `qwen/qwen3.5-9b`, thinking off; user simulator `openai/gpt-6-luna`, encoder_decoder v2;
  - patience 6, max_turns 60, the same action costs and the same evaluator.
- **Isolation:** each method runs in its own process with private copies of the SQLite databases.
- **Kept per run:**
  - `config.txt`, with hashes and commit;
  - the materialized `dataset.jsonl`;
  - raw per-turn traces, logs and latency.
- **Report:** `report.md` and `per_sample.csv`. They cover:
  - success (all samples and evaluable-only)
  - questions to the user, ambiguity recall (encoder proxy), turns, budget used
  - forced submits, format errors, tokens, cost and runtime
  - PLANPOOL operations, failure categories (including submits blocked by the pool gate), leaks, and outcomes compared per task.
- **Dry runs** (local fake OpenAI-compatible server; no paid calls):
  - `runs/dev/dryrun_fake_pilot10`: ask, pool_generate, pool_next and the user simulator all exercised; 0 leaks.
  - `runs/dev/dryrun_oracle_dev80`: positive control (above).
  - `runs/test/dryrun_fake_test220`: all 18 test databases load and evaluate; 0 leaks. Fake agent only; no model saw test data.
- **Observation from the dry runs:** if an agent keeps calling `submit` without first running `pool_generate`, each rejected call costs only 0.2 budget. A run can therefore last the full 60 turns. This is how the frozen implementation behaves; it was not changed.

## 6. Development pilot (`select_dev_pilot.py` → `dev_pilot10.txt`)
- **Rules, fixed before any run:**
  1. Eligible samples are evaluable GT, not time-dependent and not a known defect: 74 of 80.
  2. One per dev database, drawn with seed 20261212.
  3. Two more, chosen greedily for uncovered critical ambiguity types, then for less-represented databases, then for more knowledge ambiguities.
- **Selected:** alien_4, archeology_4, crypto_4, disaster_10, gaming_2, insider_8, museum_8, vaccine_6, insider_5, museum_4.
- **Coverage:**
  - All 8 dev databases.
  - All 5 critical types: knowledge_linking 10, schema_linking 6, semantic 3, lexical 2, intent 2.
  - All 5 non-critical types: sort, decimal, null, join, distinct.
  - 4 ordered and 6 unordered tasks; 0–4 knowledge ambiguities each.

## 7. Cost and runtime estimates (list prices; from the 4 earlier real runs at $0.015–0.026 per sample-run)
| run | sample-runs | expected | pessimistic* | wall clock (THREADS=4, both methods in parallel) |
|---|---|---|---|---|
| dev pilot (10) | 20 | ≈ $0.40 | ≈ $1.2 | ≈ 3–10 min |
| full dev (80) | 160 | ≈ $3 | ≈ $8 | ≈ 15–40 min |
| test (220) | 440 | ≈ $8.5 | ≈ $22 | ≈ 40–100 min |

\*Pessimistic assumes many runs go to the 60-turn limit (about $0.10 per sample-run).
