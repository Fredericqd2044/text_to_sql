# pilot10_v3: Baseline vs PLANPOOL vs PLANPOOL-V1 (10 dev tasks, code tag `planpool-opt-v1`)

- **Settings:** identical to pilot10_v2 except for the code tag and the method list (`diff config.txt`). Same 10 tasks, same models, same budget and max_turns.
- **Cost:** $0.766 billed (key delta), under the $1.00 stop and $1.50 cap. No API errors.

## Headline metrics

| metric | Baseline v2 → v3 | PLANPOOL v2 → v3 | **V1 (v3)** |
|---|---|---|---|
| success | 2 → 2 | 2 → 1 | **2** |
| critical-ambiguity recall | 0.19 → 0.22 | 0.55 → 0.45 | **0.63** |
| questions per task | 1.0 → 1.0 | 3.0 → 2.5 | 4.3 |
| runs that attempted disabled `ask` | – | 8 → 9 | **0** |
| answered items asking for a formula / calculation | – | 7 → 7 | **18** (of 43) |
| `pool_add` / `pool_drop` | – | 1/0 → 3/0 | 14 / 2 |
| first `pool_generate` turn (mean) | – | 14 → 8.4 | 8.6 |
| execute calls (total) | 28 → 42 | 38 → 30 | **11** |
| shell-quote-mangled SQL | 3 → 5 | 5 → 3 | **0** |
| mean turns / budget used | 22.5/19.6 → 21.4/20.4 | 23.6/21.8 → 25.2/21.5 | 17.9 / 19.6 |
| forced submits | 8 → 9 | 9 → 10 | 8 |
| runs with no submission | 0 → 0 | 0 → 2 | 0 |
| est. cost (list price) | $0.24 → $0.23 | $0.29 → $0.30 | $0.23 |

## Per task: final-submission success (v3) and diagnosis of V1

Each task's final SQL was executed and compared with the reference SQL on read-only copies of the databases (dev only).

| task | B | PP | V1 | V1 trace evidence |
|---|---|---|---|---|
| crypto_4 | ✓ | ✗ | ✓ | 3 targeted items, submitted at turn 8 with 9 budget left. PP used `collsum` instead of `margsum` for margin balance |
| vaccine_6 | ✓ | ✗ | ✓ | First answer was vague → **`pool_add` got the exact TBS formula** → correct first submit. PP v3 omitted the `tempdevcount` factor (PP v2 had succeeded) |
| museum_8 | ✗ | ✓ | ✗ | V1 asked about time window and missing readings, **not the join path**, and joined through `conditionassessments`, giving a wrong result. PP asked about the join path, the user named the correct path, and PP succeeded |
| archeology_4 | ✗ | ✗ | ✗ | **Exact RAR formula (`pool_add`) and correct join**, a clear gain over v2. Near miss: the reference includes `logmethod` as an output column, but the user's answer listed outputs without it. Also used `logmethod` instead of `refmark` in the "Target" test |
| disaster_10 | ✗ | ✗ | ✗ | The answer named RDE's inputs and coordination factors. V1 added follow-ups, but none asked for the remaining formula details, and it invented them (missed `1 + dp/20` and the rounding). Wrong join path |
| alien_4 | ✗ | ✗ | ✗ | Thresholds resolved. The answer flagged TOLS as "derived", but V1 did not follow up and used `techsigprob`. Ignored the unit hint for BFR. Added an unrequested `infodense > 0.8` filter, which left 1 row instead of 99 |
| gaming_2 | ✗ | ✗ | ✗ | BER formula and per-manufacturer partition both correct. Failed on an invented "latest session" filter (745 vs 490 rows), a percentile scale of 0–100 instead of `PERCENT_RANK`, and a category filter written with `IN` where the reference uses `LIKE` |
| insider_8 | ✗ | ✗ | ✗ | Obtained SDF and OMI; the final aggregate logic was wrong. PP did not submit |
| insider_5 | ✗ | ✗ | ✗ | 5 `pool_add`s and 2 `pool_drop`s eventually got the exact ratio formula (floor 0.01), but used 22 budget getting there. Final logic was wrong |
| museum_4 | ✗ | ✗ | ✗ | 5 good answers (CPI weights, CBE definition), but the final SQL had a syntax error with 1.0 budget left |

## Findings

1. **The compliance fix worked:** 0 of 10 V1 runs tried `ask` (PLANPOOL: 9 of 10). V1 asked 2.6× as many formula questions as PLANPOOL and used `pool_add` as intended. This gave the highest recall measured so far (0.63).
2. **No accuracy effect is detectable.** V1 solved 2, PLANPOOL 1, Baseline 2. The run-to-run variation is as large as the gap:
   - PLANPOOL on identical code solved {crypto_4, vaccine_6} in v2 but {museum_8} in v3.
   - The cause is the non-deterministic user simulator plus provider-side variation.
   
   With n=10, a ±1 task difference carries no signal.
3. **The bottleneck has moved from clarification to SQL construction.** In 5 of the 8 V1 failures the key requirements were obtained and then lost while writing the SQL:
   - wrong join path: museum_8, disaster_10
   - invented filters: alien_4, gaming_2
   - output column or column mapping: archeology_4
   - final logic or syntax: museum_4, insider_*

   This is the gap V2 targets (an evidence ledger plus a pre-submit check), along with the shared fixes (join and value grounding).
4. **New V1 side effects:**
   - **Under-verification:** 11 execute calls against 30 for PLANPOOL. The "build the pool before exploratory SQL" tip appears to suppress test queries. The invented filters in alien_4 and gaming_2 and the empty-join check in museum_8 went unverified.
   - **Budget pressure on hard tasks:** at 4.3 questions × 2 budget each, museum_4 and insider_5 had no budget left to debug.
   - **Duplicate `pool_add`:** the same item was added up to 3 times (museum_8, insider_5); this cost turns but no budget.
   - **Early pool initialization did not happen:** the first `pool_generate` came at turn 8.6, about the same as PLANPOOL in v3.
5. **Quoting:** V1 produced 0 shell-mangled SQL strings (Baseline 5, PLANPOOL 3). The likely cause is that the V1 demo uses double-quoted submit strings. This is plausible but unverified.

## Recommendation (no further runs launched)

- Do not freeze V1 as better on accuracy. It is a clear improvement in protocol compliance and clarification quality, which the paper's method requires.
- The next measurable gains likely come from grounding the SQL, not from asking more questions.
- Any claimed accuracy difference needs larger n: 80 dev tasks, and ideally 2 seeds for the pilot subset.
