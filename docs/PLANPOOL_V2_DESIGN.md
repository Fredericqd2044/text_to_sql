# PLANPOOL-V2 design: structured evidence grounding (not implemented)

## Problem (dev pilot pilot10_v2, 10 tasks)
PLANPOOL raised critical-ambiguity recall from 0.19 to 0.55, but execution accuracy stayed at 2/10. The traces show three ways resolved information fails to reach the final SQL:

1. **Resolved but not used.**
   - archeology_4: the exact RAR formula was obtained via `pool_add`, but the requested `logmethod` output column was dropped and the join key was wrong.
   - museum_8: "sensitive artifacts" was resolved correctly, but the light readings were joined via the wrong table path.
2. **Partially resolved.**
   - disaster_10: the answer named the formula's inputs but not the formula, and the agent guessed the weights.
   - gaming_2: a knowledge-base formula was never asked about.
   - Only 1 `pool_add` in 10 tasks.
3. **Lost in context.** Agent prompts average about 11k tokens per turn. Answers given 10–20 turns earlier are buried in the history when a 9B model writes the final SQL, and 9 of 10 runs ended in a forced submit, without a deliberate final check.

V1 targets (2) through the prompt. V2 targets (1) and (3).

## Proposed mechanism: harness-maintained evidence ledger + one free tool + pinned rendering

| Option | Pros | Cons for a 9B model | Verdict |
|---|---|---|---|
| Prompt instructions only ("keep track of…") | Zero code | The pilot shows instructions aren't reliably followed; nothing persists outside the growing context | Not enough on its own |
| External state, auto-filled by the harness | Deterministic; costs no agent actions; can't be forgotten | Only captures what the harness can observe (pool Q/A, knowledge-base lookups) | **Core of V2** |
| Evidence-management tool called by the agent | Captures agent-derived facts (joins, valid values, output columns) | Extra actions; small models may skip it | **Add as one free, optional tool** |
| Separate "SQL planner" LLM call | Strong grounding | Doubles cost; a second model is a confound | Out of scope |

### 1. Ledger (per sample, stored on `SampleStatus` like `pool`)
```
requirements:  [{id, text, source: "request" | "pool#3"}]
definitions:   [{name, formula, source: "KB:<name>" | "pool#5"}]
schema:        {tables: [...], columns: [{name, meaning}], joins: [{left, right, verified: bool}]}
filters:       [{expr, values_checked: bool}]
aggregation:   {grain, group_by}
outputs:       [{name, expr}]      order_limit: {order_by, limit}
uncertainties: [{text, pool_item?}]
```

### 2. Auto-filling (harness; no agent action)
- Every answered pool item becomes a `requirements` entry with its question, phrase and answer. If the answer contains a formula pattern (`=`, ×, ÷, "divided by"…), it's also added to `definitions`.
- Every `get_knowledge_definition` result becomes a `definitions` entry. This is public, unmasked knowledge only; masked knowledge-base entries stay masked.
- Every pending or `asked` pool item, and every `pool_drop` reason, is reflected under `uncertainties`.

### 3. One free tool: `evidence(kind, text)`
- `kind` ∈ {join, filter, values, output, aggregation, uncertainty, requirement}. Cost 0, like the internal pool tools.
- **Example:** `evidence("join", "usagerecords.showcaserefused = environmentalreadingscore.showcaseref")`.
- **`resolve` form:** `evidence("resolve", "<id>")` closes an uncertainty.

### 4. Pinned rendering
- The ledger is rendered as a compact block (max about 1,000 tokens) placed right before the latest observation on every turn, not only in the history.
- This is the main lever against the 11k-token history burying earlier answers.
- **Later option, V2b:** truncate older history turns, since the ledger summarizes them. Measured separately because it changes the context.

### 5. Pre-submit consistency check (free, at most once per submission attempt; no evaluator call)
When the agent submits, the harness first compares the SQL against the ledger. Only problems the ledger can detect are reported back:
- the SQL's output columns vs `outputs` (count and names);
- missing `definitions` terms;
- open `uncertainties`;
- an empty result. The official evaluator always fails an empty result, and the harness can see emptiness by executing the SQL on the agent's own database copy.

The agent can then confirm with `submit` again or revise. This replaces a wasted evaluated submit (cost 3) with a free self-check.

## Information-safety rules (must hold; add tests like the V1 ones)
- Ledger content comes only from:
  - the agent's own actions;
  - simulator answers to the agent's questions;
  - schema, column meanings and the unmasked knowledge base, which the agent could already read.
- Never from `sol_sql`, `user_query_ambiguity`, `knowledge_ambiguity`, `deleted_knowledge`, `external_knowledge`, `test_cases` or `conditions`.
- The pre-submit check executes only the agent's SQL. It never runs or compares against the ground truth.
- Static and runtime leak checks are extended to the rendered ledger.

## Evaluation plan (dev only)
Run ablations on the same 10 pilot tasks first, then on all 80 dev tasks:
1. V1
2. V1 + auto ledger (no tool)
3. V1 + auto ledger + `evidence` tool
4. Configuration 3 + pre-submit check

Metrics:
- execution accuracy and first-submission accuracy;
- recall;
- **transfer rate**: answered pool items whose content appears in the final SQL, hand-annotated on the dev pilot;
- turns and cost.

Variance control: the user simulator (gpt-6-luna) has no temperature control, so methods are compared within the same batch, and borderline differences need repeated seeds.

## General improvements to apply equally to Baseline and PLANPOOL (a separate "common" layer, not V2)
These address failures seen in both methods. If adopted, Baseline must be re-run with them, and the original Baseline is kept as the reproduction reference.

1. **Quote handling:** literals written as `'"'"'High'"'"'` broke 3 Baseline gaming_2 submits and PLANPOOL's final museum_4 SQL. Either add a one-line instruction ("write SQL string literals with plain single quotes") or normalize this exact pattern in `parse_action_arg`. The second is an infrastructure fix, so it would be documented as such.
2. **Repeated failing query detector:** insider_8 ran the same syntax error 7 times. The harness appends "this exact SQL already failed with …" to a repeated failing execute.
3. **Empty-result warning:** the evaluator always fails an empty result (museum_8 in both methods), so a free notice can be added when `execute` returns no rows.
4. **Value grounding tip:** check DISTINCT values before filtering on categorical columns (gaming_2: `IN ('Wireless','Bluetooth')` vs `LIKE`).
5. **Output checklist tip:** before submitting, list the requested output columns and check that each is in the SELECT (archeology_4 and museum_4 each missed one).
6. **Budget tip:** reserve enough budget for execute + submit. 17 of 20 pilot runs ended in a forced submit.

The rejected-submit loop (repeated gated submits at 0.2 each) is PLANPOOL-specific. A possible rule: after 3 consecutive gate rejections, the next one charges the full submit cost. It changes the reproduction semantics, so it belongs to V2, not to the common layer.
