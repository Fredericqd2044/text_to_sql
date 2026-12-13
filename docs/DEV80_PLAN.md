# Full-dev evaluation plan (dev80_v1): prepared, not launched

## What runs
- **Methods:** Baseline, original PLANPOOL and PLANPOOL-V1, run concurrently in one batch.
- **Tasks:** all 80 dev tasks (`splits/dev_all80.txt`). This includes the 10 pilot tasks, re-run fresh so that every comparison comes from the same batch.
- **Code and settings:** code tag `planpool-opt-v1` (d33c376). Within this tag, `baseline` and `planpool` are byte-identical to `baseline-working-v1` and `planpool-impl-v1` (tested). Models, prompts, budgets, tools, max_turns=60, patience 6 and evaluator are unchanged from the pilots.
- **Data:** no test-split access (`run_batch.sh` refuses to touch the test split unless ALLOW_TEST=1 is set).

## Estimates
| item | basis | estimate |
|---|---|---|
| cost, list price | pilot10_v3: $0.0767 per task for 3 methods; dev80 mean budget is 0.96× pilot's | **≈ $5.90** |
| cost, billed | pilot10_v2 billed 60% of list price; pilot10_v3 billed 100% | **$3.5 – $6.0** |
| upper planning bound | +25% for the heavy tail of per-task cost (pilot max $0.065) | $7.5 |
| runtime | pilot10_v3: slowest method 316 s for 10 tasks at 4 threads; ×8 | **≈ 45 min (40–60)** |
| OpenRouter credit | checked with a free credits call | $28.51 remaining |

## Guards
- `STOP_USD=8.00`: the guard stops all workers when spend reaches $8.00. Spend is the larger of the key-usage delta and the list-price estimate.
- `MAX_USD=9.00`: the hard cap, leaving room for in-flight calls and key-usage reporting lag.
- API-failure stop: the run stops on any non-retryable error, a fatal worker error or a 402, and is marked `API_ERROR_STOPPED`.
- If either guard stops the run, it is reported as incomplete. Unfinished tasks are not re-run silently.

## Command
```
cd ~/nlp-planpool
CODE_TAG=planpool-opt-v1 METHODS="baseline planpool planpool_v1" MAX_USD=9.00 STOP_USD=8.00 \
SPLIT=dev SELECTION=splits/dev_all80.txt bash run_with_budget.sh dev80_v1 > runs/dev/dev80_v1.console.log 2>&1
python3 -I analyze_dev80.py runs/dev/dev80_v1 > runs/dev/dev80_v1/ANALYSIS_AUTO.md
```

## Pre-registered analysis (frozen before any full-dev outcome)
- **Categories:** `splits/categorize_dev.py` → `splits/dev_categories.json` and `DEV_CATEGORIES.md`, with hypotheses H1–H4; hashes in `checkpoints/dev_categories.sha256`.
- **Analysis code:** `analyze_dev80.py`; the hashes of it, `batch_report.py` and the subset lists are in `checkpoints/analysis_dev80.sha256`. The analysis script refuses to run if the category files changed.
- **Validation:** tested on pilot10_v2, pilot10_v3 and a free fake-server run of 80 tasks × 3 methods (`runs/dev/dryrun_dev80_3m`).
- **Primary endpoint:** execution accuracy on all 80 tasks, with paired comparisons (exact McNemar test plus a paired-bootstrap 95% CI). The pilot10 and rest70 results are reported separately; rest70 is the unbiased replication.
- **Secondary endpoints:** recall, clarification-quality and tool-use metrics, failure taxonomy, subgroups (exploratory), artifacts, and the share of failures V2 could address.
- **Limitation:** each method runs once per task. Run-to-run variance (the user simulator is non-deterministic) is estimated only for the 10 pilot tasks, which have 2–3 runs.
