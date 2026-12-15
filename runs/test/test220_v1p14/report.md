# Batch report: test220_v1p14

```
exp=test220_v1p14 split=test
source=mini_interact_test.jsonl sha256=19cc1cbb530fdd22b27c901d80458e35c95c5c50ebc6a4064d02b8f07c2d6fd1
selection=<all> subset_sha256=19cc1cbb530fdd22b27c901d80458e35c95c5c50ebc6a4064d02b8f07c2d6fd1
code_tag=planpool-fixed-v1 code_tree=5742a98358b89800351cfef9345ec645e2abc902 repo_commit=f679b3c2bbed76f54a3716954180ee15ad047cce
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
harness_fixes=1
patience=14 max_turns=60 threads=4 methods=planpool_v1 sequential=0
dbs=cold_chain_pharma_compliance credit cross_db cybermarket exchange_traded_funds fake households hulushows labor_certification_applications mental news organ_transplant planets_data polar reverse_logistics robot solar virtual
started=2026-12-14T17:20:16Z
finished=2026-12-14T20:43:54Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | planpool_v1 |
|---|---|
| n | 220 |
| INVALID (API error in trace) / stopped early | 0 / 0 |
| ended at max_turns | 5 |
| success rate | 0.250 (55) |
| success rate (GT-evaluable only) | 0.251 (n=219) |
| mean questions to user | 3.44 |
| mean ambiguity recall (encoder proxy) | 0.562 |
| mean turns | 23.2 |
| mean budget used | 25.3 |
| forced submits | 162 |
| format errors (total) | 1 |
| tokens agent in/out | 80358658/2638523 |
| tokens user-sim in/out | 5487825/198615 |
| est. cost USD (list price) | 7.6398 |
| wall clock | wall_clock_seconds=12217 |
| pool ops gen/next/view/drop/add | 218/756/22/108/140 |
| LEAKS (must be 0) | 0 |

## Failure categories (heuristic)

- planpool_v1: wrong_result_budget_exhausted=157, success=55, max_turns_reached=5, no_submission=3
