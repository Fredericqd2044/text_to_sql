# Batch report: dryrun_fake_test220

```
exp=dryrun_fake_test220 split=test
source=mini_interact_test.jsonl sha256=19cc1cbb530fdd22b27c901d80458e35c95c5c50ebc6a4064d02b8f07c2d6fd1
selection=<all> subset_sha256=19cc1cbb530fdd22b27c901d80458e35c95c5c50ebc6a4064d02b8f07c2d6fd1
code_tag=planpool-impl-v1 commit=b00b4486e52b6e3b544350c25ea4163ba4a55afd
agent=openrouter/qwen/qwen3.5-9b (thinking disabled)  user=openrouter/openai/gpt-6-luna
user_sim=encoder_decoder v2 (clear query: record 'query' if present, else amb_user_query fallback)
patience=6 max_turns=60 threads=8 methods=baseline planpool sequential=0
dbs=cold_chain_pharma_compliance credit cross_db cybermarket exchange_traded_funds fake households hulushows labor_certification_applications mental news organ_transplant planets_data polar reverse_logistics robot solar virtual
started=2026-12-12T21:19:21Z
finished=2026-12-12T21:26:22Z
```

Reference source: OFFICIAL (teammate-provided official Mini-Interact GT)
gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv

| metric | baseline | planpool |
|---|---|---|
| n | 220 | 220 |
| success rate | 0.009 (2) | 0.009 (2) |
| success rate (GT-evaluable only) | 0.009 (n=219) | 0.009 (n=219) |
| mean questions to user | 1.00 | 1.00 |
| mean ambiguity recall (encoder proxy) | 0.000 | 0.000 |
| mean turns | 7.0 | 8.0 |
| mean budget used | 20.0 | 20.0 |
| forced submits | 218 | 218 |
| format errors (total) | 0 | 0 |
| tokens agent in/out | 4394799/30740 | 5578013/35140 |
| tokens user-sim in/out | 1430178/8800 | 1429738/8800 |
| est. cost USD (list price) | 0.5159 | 0.6146 |
| wall clock | wall_clock_seconds=416 | wall_clock_seconds=421 |
| pool ops gen/next/view/drop/add | 0/0/0/0/0 | 220/220/0/0/0 |
| LEAKS (must be 0) | 0 | 0 |

## Failure categories (heuristic)

- baseline: wrong_result_budget_exhausted=218, success=2
- planpool: wrong_result_budget_exhausted=218, success=2

## Paired outcomes (baseline vs planpool, n=220)

- both succeed: 2 ['households_1', 'planets_data_19']
- only baseline: 0 []
- only planpool: 0 []
- both fail: 218 ['cold_chain_pharma_compliance_1', 'cold_chain_pharma_compliance_10', 'cold_chain_pharma_compliance_15', 'cold_chain_pharma_compliance_16', 'cold_chain_pharma_compliance_17', 'cold_chain_pharma_compliance_2', 'cold_chain_pharma_compliance_3', 'cold_chain_pharma_compliance_4', 'cold_chain_pharma_compliance_5', 'cold_chain_pharma_compliance_6', 'cold_chain_pharma_compliance_8', 'cold_chain_pharma_compliance_9', 'credit_1', 'credit_10', 'credit_2', 'credit_3', 'credit_4', 'credit_5', 'credit_6', 'credit_7', 'credit_8', 'credit_9', 'cross_db_1', 'cross_db_10', 'cross_db_2', 'cross_db_3', 'cross_db_4', 'cross_db_5', 'cross_db_6', 'cross_db_7', 'cross_db_8', 'cross_db_9', 'cybermarket_1', 'cybermarket_10', 'cybermarket_2', 'cybermarket_3', 'cybermarket_4', 'cybermarket_5', 'cybermarket_6', 'cybermarket_7', 'cybermarket_8', 'cybermarket_9', 'exchange_traded_funds_1', 'exchange_traded_funds_13', 'exchange_traded_funds_14', 'exchange_traded_funds_16', 'exchange_traded_funds_17', 'exchange_traded_funds_18', 'exchange_traded_funds_19', 'exchange_traded_funds_2', 'exchange_traded_funds_20', 'exchange_traded_funds_3', 'exchange_traded_funds_4', 'exchange_traded_funds_5', 'exchange_traded_funds_9', 'fake_1', 'fake_10', 'fake_2', 'fake_3', 'fake_4', 'fake_5', 'fake_6', 'fake_7', 'fake_8', 'fake_9', 'households_10', 'households_11', 'households_12', 'households_14', 'households_15', 'households_16', 'households_17', 'households_19', 'households_2', 'households_3', 'households_4', 'households_5', 'households_6', 'households_7', 'hulushows_1', 'hulushows_10', 'hulushows_11', 'hulushows_12', 'hulushows_13', 'hulushows_14', 'hulushows_15', 'hulushows_16', 'hulushows_18', 'hulushows_19', 'hulushows_2', 'hulushows_3', 'hulushows_5', 'hulushows_6', 'hulushows_7', 'hulushows_9', 'labor_certification_applications_1', 'labor_certification_applications_11', 'labor_certification_applications_13', 'labor_certification_applications_14', 'labor_certification_applications_15', 'labor_certification_applications_17', 'labor_certification_applications_19', 'labor_certification_applications_2', 'labor_certification_applications_20', 'labor_certification_applications_3', 'labor_certification_applications_4', 'labor_certification_applications_6', 'labor_certification_applications_7', 'mental_1', 'mental_10', 'mental_2', 'mental_3', 'mental_4', 'mental_5', 'mental_6', 'mental_7', 'mental_8', 'mental_9', 'news_1', 'news_10', 'news_11', 'news_2', 'news_3', 'news_4', 'news_5', 'news_6', 'news_7', 'news_8', 'news_9', 'organ_transplant_1', 'organ_transplant_10', 'organ_transplant_13', 'organ_transplant_16', 'organ_transplant_17', 'organ_transplant_19', 'organ_transplant_2', 'organ_transplant_20', 'organ_transplant_22', 'organ_transplant_4', 'organ_transplant_6', 'organ_transplant_7', 'organ_transplant_8', 'organ_transplant_9', 'planets_data_1', 'planets_data_10', 'planets_data_11', 'planets_data_12', 'planets_data_13', 'planets_data_14', 'planets_data_15', 'planets_data_16', 'planets_data_17', 'planets_data_18', 'planets_data_2', 'planets_data_4', 'planets_data_5', 'planets_data_6', 'planets_data_7', 'planets_data_8', 'polar_1', 'polar_10', 'polar_11', 'polar_2', 'polar_3', 'polar_4', 'polar_5', 'polar_6', 'polar_7', 'polar_8', 'polar_9', 'reverse_logistics_1', 'reverse_logistics_10', 'reverse_logistics_11', 'reverse_logistics_12', 'reverse_logistics_13', 'reverse_logistics_14', 'reverse_logistics_15', 'reverse_logistics_16', 'reverse_logistics_17', 'reverse_logistics_18', 'reverse_logistics_19', 'reverse_logistics_2', 'reverse_logistics_20', 'reverse_logistics_3', 'reverse_logistics_4', 'reverse_logistics_5', 'reverse_logistics_6', 'robot_1', 'robot_10', 'robot_2', 'robot_3', 'robot_4', 'robot_5', 'robot_6', 'robot_7', 'robot_8', 'robot_9', 'solar_1', 'solar_10', 'solar_11', 'solar_2', 'solar_3', 'solar_4', 'solar_5', 'solar_6', 'solar_7', 'solar_8', 'solar_9', 'virtual_1', 'virtual_10', 'virtual_2', 'virtual_3', 'virtual_4', 'virtual_5', 'virtual_6', 'virtual_7', 'virtual_8', 'virtual_9']
