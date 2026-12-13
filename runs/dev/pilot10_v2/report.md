# Batch report: pilot10_v2

```
exp=pilot10_v2 split=dev
source=mini_interact_dev.jsonl sha256=850064bc37757f99a35fc5d723459396028eb113b6043cad74d760c20839a04f
selection=splits/dev_pilot10.txt subset_sha256=5b07a4e57df335b80466c620ea6deec259380c1a02c6b779f6271c6d079e2841
code_tag=planpool-impl-v1 commit=b00b4486e52b6e3b544350c25ea4163ba4a55afd
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=4 methods=baseline planpool sequential=0
dbs=alien archeology crypto disaster gaming insider museum vaccine
started=2026-12-12T21:59:38Z
finished=2026-12-12T22:05:03Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool |
|---|---|---|
| n | 10 | 10 |
| INVALID (API error in trace) / unfinished | 0 / 0 | 0 / 0 |
| success rate | 0.200 (2) | 0.200 (2) |
| success rate (GT-evaluable only) | 0.200 (n=10) | 0.200 (n=10) |
| mean questions to user | 1.00 | 3.00 |
| mean ambiguity recall (encoder proxy) | 0.192 | 0.550 |
| mean turns | 22.5 | 23.6 |
| mean budget used | 19.6 | 21.8 |
| forced submits | 8 | 9 |
| format errors (total) | 0 | 0 |
| tokens agent in/out | 2615893/116902 | 2967529/109181 |
| tokens user-sim in/out | 76280/3443 | 231126/7602 |
| est. cost USD (list price) | 0.2407 | 0.2865 |
| wall clock | wall_clock_seconds=325 | wall_clock_seconds=233 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 9/30/0/0/1 |
| LEAKS (must be 0) | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=8, success=2
- planpool: wrong_result_budget_exhausted=8, success=2

## Paired outcomes (baseline vs planpool, n=10)

- both succeed: 2 ['crypto_4', 'vaccine_6']
- only baseline: 0 []
- only planpool: 0 []
- both fail: 8 ['alien_4', 'archeology_4', 'disaster_10', 'gaming_2', 'insider_5', 'insider_8', 'museum_4', 'museum_8']
