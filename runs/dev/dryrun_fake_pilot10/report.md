# Batch report: dryrun_fake_pilot10

```
exp=dryrun_fake_pilot10 split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=splits/dev_pilot10.txt subset_sha256=5b07a4e57df335b80466c620ea6deec259380c1a02c6b779f6271c6d079e2841
code_tag=planpool-impl-v1 commit=b00b4486e52b6e3b544350c25ea4163ba4a55afd
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=4 methods=baseline planpool sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-12T21:16:56Z
finished=2026-12-12T21:17:03Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself (unsolvable); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool |
|---|---|---|
| n | 10 | 10 |
| success rate | 0.000 (0) | 0.000 (0) |
| success rate (GT-evaluable only) | 0.000 (n=10) | 0.000 (n=10) |
| mean questions to user | 1.00 | 1.00 |
| mean ambiguity recall (encoder proxy) | 0.000 | 0.000 |
| mean turns | 7.2 | 8.2 |
| mean budget used | 20.6 | 20.6 |
| forced submits | 10 | 10 |
| format errors (total) | 0 | 0 |
| tokens agent in/out | 208120/1440 | 262941/1640 |
| tokens user-sim in/out | 68393/400 | 68373/400 |
| est. cost USD (list price) | 0.0245 | 0.0290 |
| wall clock | wall_clock_seconds=7 | wall_clock_seconds=7 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 10/10/0/0/0 |
| LEAKS (must be 0) | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=10
- planpool: wrong_result_budget_exhausted=10

## Paired outcomes (baseline vs planpool, n=10)

- both succeed: 0 []
- only baseline: 0 []
- only planpool: 0 []
- both fail: 10 ['alien_4', 'archeology_4', 'crypto_4', 'disaster_10', 'gaming_2', 'insider_5', 'insider_8', 'museum_4', 'museum_8', 'vaccine_6']
