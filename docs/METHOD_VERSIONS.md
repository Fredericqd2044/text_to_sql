# Versions: reproduction vs infrastructure vs our methods

| Layer | What | Where / tag | Changes agent behaviour? |
|---|---|---|---|
| **Upstream** | BIRD-Interact Mini-Interact agent (ReAct text actions, budget, user simulator v2, evaluator) | upstream commit a0c1eed | — |
| **Infrastructure fixes** (needed to run; apply to all methods) | OpenRouter routing; SQLite fixes ported from the official agent (`parse_action_arg`, error text in observations) | `baseline-working-v1` (102d023) | No intended change. These restore upstream behaviour on SQLite/OpenRouter. |
| **Reproduction** | PLANPOOL as in arXiv 2610.02739v1 (Figure 12 note verbatim, pool tools, POPTOP ranking, masked ask, submission gate). Mini-Interact adaptations: pool_next costs 2, other pool tools cost 0, gate lifted on forced submit | `planpool-impl-v1` (b00b448), `--method planpool` | Yes: this is the method being reproduced |
| **Experiment harness** (outside the agent repo; no effect on prompts or actions) | Official dev/test integration, `run_batch.sh` (hash and tag checks, private databases), `run_with_budget.sh` + `budget_guard.py` (stops on spend or on any API failure), `batch_report.py`, leak checks, dev pilot selection | `~/nlp-planpool/*.py`, `*.sh`, `splits/`; hashes in `checkpoints/pipeline_v*.sha256` | No |
| **Our method: PLANPOOL-V1** | Prompt-compliance variant: the `ask()` documentation, tips and demo are replaced by pool equivalents; early pool initialization; questions targeting formulas, definitions, units, filters, aggregation and outputs; `pool_add` on vague answers; guidance on `pool_drop` / `pool_view` | branch `planpool-opt`, tag `planpool-opt-v1` (d33c376), `--method planpool_v1` | Prompt only. Tools, costs, ranking, gate, budget, models and max_turns are identical (tested) |
| **Our method: PLANPOOL-V2** (designed, not implemented) | Structured evidence grounding | `docs/PLANPOOL_V2_DESIGN.md` | — |

## Reproducibility guarantees (checked by `tests/test_planpool_v1.py`)

- At `planpool-opt-v1`, the initial prompts of `--method baseline` and `--method planpool` are byte-identical to `planpool-impl-v1` for all 80 dev records.
- Under a scripted fake agent, `planpool` and `planpool_v1` produce identical action, observation, reward and budget histories and identical final pools. Only the prompt differs.
- The Baseline prompt (at `baseline-working-v1`) is unchanged (`tests/test_planpool_integration.py`).

## Results provenance

- `runs/dev/pilot10_v1`: **invalid**. API credits ran out (`INVALID_RUN.md`); traces are kept.
- `runs/dev/pilot10_v2`: valid pilot, baseline + planpool at `planpool-impl-v1`. Frozen; do not re-run the report with `REPORT_OVERWRITE=1`.
- `runs/*/dryrun_*`: fake-server pipeline tests. Not results.
- The test split has not been used by any model run since the integration.
