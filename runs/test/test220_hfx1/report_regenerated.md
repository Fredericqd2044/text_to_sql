# Batch report: test220_hfx1

```
exp=test220_hfx1 split=test
source=mini_interact_test.jsonl sha256=19cc1cbb530fdd22b27c901d80458e35c95c5c50ebc6a4064d02b8f07c2d6fd1
selection=<all> subset_sha256=19cc1cbb530fdd22b27c901d80458e35c95c5c50ebc6a4064d02b8f07c2d6fd1
code_tag=harness-fixes-v1 code_tree=51d69f4902c57a5fc427bfe0ffbeebe2abb15624 repo_commit=7cbb277b8adfa26a22b444a5f5bf54371c68b4a8
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
harness_fixes=1
patience=6 max_turns=60 threads=4 methods=baseline planpool planpool_v1 sequential=0
dbs=cold_chain_pharma_compliance credit cross_db cybermarket exchange_traded_funds fake households hulushows labor_certification_applications mental news organ_transplant planets_data polar reverse_logistics robot solar virtual
started=2026-12-13T16:06:15Z
DEVIATION planpool: stalled 17:32-18:12 UTC in turn 16 on a runaway agent SQL query (busy_timeout did not bound execution).
  Killed; fixed (commit 1babf20: real 30 s execution timeout + resume restores harness-fix state); resumed from end of turn 15
  (results.turn15.backup.jsonl) with --resume. baseline and planpool_v1 ran without the execution-timeout fix.
finished=2026-12-13T19:21:09Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool | planpool_v1 |
|---|---|---|---|
| n | 220 | 220 | 220 |
| INVALID (API error in trace) / stopped early | 0 / 0 | 0 / 0 | 0 / 0 |
| ended at max_turns | 0 | 2 | 0 |
| success rate | 0.145 (32) | 0.132 (29) | 0.214 (47) |
| success rate (GT-evaluable only) | 0.146 (n=219) | 0.132 (n=219) | 0.215 (n=219) |
| mean questions to user | 1.88 | 2.03 | 3.44 |
| mean ambiguity recall (encoder proxy) | 0.309 | 0.425 | 0.589 |
| mean turns | 17.9 | 21.4 | 18.4 |
| mean budget used | 20.0 | 20.2 | 19.4 |
| forced submits | 192 | 196 | 176 |
| format errors (total) | 0 | 1 | 1 |
| tokens agent in/out | 54270341/2341801 | 66688006/2360392 | 60588816/2075919 |
| tokens user-sim in/out | 3102452/127287 | 3191534/108593 | 5548496/201403 |
| est. cost USD (list price) | 5.1640 | 6.1964 | 5.9377 |
| wall clock | wall_clock_seconds=10481 | wall_clock_seconds=7482 | wall_clock_seconds=11694 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 233/447/6/2/19 | 223/757/4/11/145 |
| LEAKS (must be 0) | 0 | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=188, success=32
- planpool: wrong_result_budget_exhausted=185, success=29, no_submission=4, max_turns_reached=2
- planpool_v1: wrong_result_budget_exhausted=169, success=47, submit_blocked_by_pool_gate=2, no_submission=2
