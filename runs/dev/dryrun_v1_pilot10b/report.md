# Batch report: dryrun_v1_pilot10b

```
exp=dryrun_v1_pilot10b split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=splits/dev_pilot10.txt subset_sha256=5b07a4e57df335b80466c620ea6deec259380c1a02c6b779f6271c6d079e2841
code_tag=planpool-opt-v1 commit=d33c3769212d3b9628c3b5b0678516b071735146
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=4 methods=planpool planpool_v1 sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-12T22:17:37Z
finished=2026-12-12T22:17:45Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | planpool | planpool_v1 |
|---|---|---|
| n | 10 | 10 |
| INVALID (API error in trace) / stopped early | 0 / 0 | 0 / 0 |
| ended at max_turns | 0 | 0 |
| success rate | 0.000 (0) | 0.000 (0) |
| success rate (GT-evaluable only) | 0.000 (n=10) | 0.000 (n=10) |
| mean questions to user | 1.00 | 1.00 |
| mean ambiguity recall (encoder proxy) | 0.000 | 0.000 |
| mean turns | 8.2 | 8.2 |
| mean budget used | 20.6 | 20.6 |
| forced submits | 10 | 10 |
| format errors (total) | 0 | 0 |
| tokens agent in/out | 262941/1640 | 319993/1640 |
| tokens user-sim in/out | 68373/400 | 68373/400 |
| est. cost USD (list price) | 0.0290 | 0.0338 |
| wall clock | wall_clock_seconds=8 | wall_clock_seconds=8 |
| pool ops gen/next/view/drop/add | 10/10/0/0/0 | 10/10/0/0/0 |
| LEAKS (must be 0) | 0 | 0 |

## Failure categories (heuristic)

- planpool: wrong_result_budget_exhausted=10
- planpool_v1: wrong_result_budget_exhausted=10

## Paired outcomes (planpool vs planpool_v1, n=10)

- both succeed: 0 []
- only planpool: 0 []
- only planpool_v1: 0 []
- both fail: 10 ['alien_4', 'archeology_4', 'crypto_4', 'disaster_10', 'gaming_2', 'insider_5', 'insider_8', 'museum_4', 'museum_8', 'vaccine_6']
