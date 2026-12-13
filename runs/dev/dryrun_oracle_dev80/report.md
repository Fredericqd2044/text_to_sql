# Batch report: dryrun_oracle_dev80

```
exp=dryrun_oracle_dev80 split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=<all> subset_sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
code_tag=planpool-impl-v1 commit=b00b4486e52b6e3b544350c25ea4163ba4a55afd
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=8 methods=baseline planpool sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-12T21:18:20Z
finished=2026-12-12T21:18:33Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself (unsolvable); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool |
|---|---|---|
| n | 80 | 80 |
| success rate | 0.950 (76) | 0.950 (76) |
| success rate (GT-evaluable only) | 0.987 (n=77) | 0.987 (n=77) |
| mean questions to user | 0.00 | 0.00 |
| mean ambiguity recall (encoder proxy) | 0.000 | 0.000 |
| mean turns | 1.3 | 2.3 |
| mean budget used | 3.9 | 3.9 |
| forced submits | 4 | 4 |
| format errors (total) | 0 | 0 |
| tokens agent in/out | 297666/2060 | 562479/3660 |
| tokens user-sim in/out | 0/0 | 0/0 |
| est. cost USD (list price) | 0.0248 | 0.0471 |
| wall clock | wall_clock_seconds=12 | wall_clock_seconds=13 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 80/0/0/0/0 |
| LEAKS (must be 0) | 0 | 0 |

## Failure categories (heuristic)

- baseline: success=76, wrong_result_budget_exhausted=4
- planpool: success=76, wrong_result_budget_exhausted=4

## Paired outcomes (baseline vs planpool, n=80)

- both succeed: 76 ['alien_1', 'alien_10', 'alien_2', 'alien_3', 'alien_4', 'alien_5', 'alien_6', 'alien_7', 'alien_8', 'alien_9', 'archeology_1', 'archeology_10', 'archeology_2', 'archeology_3', 'archeology_4', 'archeology_5', 'archeology_6', 'archeology_7', 'archeology_8', 'archeology_9', 'crypto_1', 'crypto_10', 'crypto_2', 'crypto_3', 'crypto_4', 'crypto_5', 'crypto_6', 'crypto_7', 'crypto_8', 'crypto_9', 'disaster_1', 'disaster_2', 'disaster_3', 'disaster_4', 'disaster_5', 'disaster_6', 'disaster_7', 'disaster_8', 'disaster_9', 'gaming_1', 'gaming_10', 'gaming_2', 'gaming_3', 'gaming_4', 'gaming_5', 'gaming_6', 'gaming_7', 'gaming_8', 'gaming_9', 'insider_10', 'insider_2', 'insider_3', 'insider_4', 'insider_5', 'insider_6', 'insider_7', 'insider_8', 'insider_9', 'museum_1', 'museum_10', 'museum_2', 'museum_3', 'museum_4', 'museum_5', 'museum_6', 'museum_7', 'museum_8', 'museum_9', 'vaccine_10', 'vaccine_3', 'vaccine_4', 'vaccine_5', 'vaccine_6', 'vaccine_7', 'vaccine_8', 'vaccine_9']
- only baseline: 0 []
- only planpool: 0 []
- both fail: 4 ['disaster_10', 'insider_1', 'vaccine_1', 'vaccine_2']
