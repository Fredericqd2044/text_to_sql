# pilot10_v2: dev pilot analysis (10 dev tasks; official GT; code planpool-impl-v1)
Valid run: 20/20 finished, 0 API errors, 0 leaks. Actual billed $0.316 (key delta); list-price estimate $0.527.
Sources: report.md, per_sample.csv, trace_digest.txt, first_submit.json.

## Primary failure cause per failed run (from traces + replay of the final SQL against the dev GT)
| task | Baseline | PLANPOOL |
|---|---|---|
| alien_4 | budget: 38 exploration actions, first question at T39; final SQL uses a non-existent column | budget: pool generated at T38; 1 of 4 items answered; TOLS (KB) never resolved |
| archeology_4 | ambiguity: no question; wrong RAR formula | schema/SQL generation: RAR formula resolved via pool_add, but `logmethod` column omitted and wrong join key |
| disaster_10 | evaluation artifact: same 999 rows as GT; two rows with equal sort key (float noise ~2e-16) swapped under the order-sensitive comparison | ambiguity: vague answer ("adjust by distribution points…") not followed up; wrong formula |
| gaming_2 | ambiguity: no question; wrong BER and no wireless filter (plus 3 submits with quoting errors: tool usage) | ambiguity + value grounding: BER (KB) never asked (missing ×10); `IN ('Wireless','Bluetooth')` vs `LIKE` → 223 vs 490 rows |
| insider_5 | budget/late clarification: first question at T23; wrong metric; invalid column | ambiguity (partial): 3 questions for 6 ambiguities; high-risk profile and OMI definitions not obtained |
| insider_8 | ambiguity: OMI (KB) formula never asked → AVG(modfreq) | tool use/SQL generation: never called pool_generate; 7 identical syntax-error executes; forced submit with wrong join |
| museum_4 | budget: first question at T39; wrong CPI source | SQL generation/tool use: CPI weights guessed after partial answer; 4 ORDER BY errors; shell-style quoting broke final SQL |
| museum_8 | schema grounding: wrong join path to light readings → 0 rows | schema grounding: same wrong join path (the "sensitive" ambiguity was resolved correctly) |
