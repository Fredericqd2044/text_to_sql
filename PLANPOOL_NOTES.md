# PLANPOOL on Mini-Interact — implementation notes

Code: `BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent/` (local git; tags `baseline-working-v1`, `planpool-impl-v1`; nothing pushed).

## Commands
```bash
cd ~/nlp-planpool
# one sample; index into the data file (selfgt5: 0 alien_1, 1 alien_2, 2 alien_8, 3 polar_7, 4 credit_3)
DATA=$PWD/data/mini-interact/mini_interact_selfgt5.jsonl METHOD=baseline bash run_baseline_one.sh 4
DATA=$PWD/data/mini-interact/mini_interact_selfgt5.jsonl METHOD=planpool bash run_baseline_one.sh 4
.venv/bin/python -I summarize_run.py runs/<run_dir>          # outcome, pool, tokens, cost, leak check

# tests (no API cost)
cd BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent
PYTHONPATH=$PWD ~/nlp-planpool/.venv/bin/python tests/test_planpool_unit.py
~/nlp-planpool/.venv/bin/python tests/test_planpool_integration.py ~/nlp-planpool/data/mini-interact/mini_interact_selfgt5.jsonl
```

## Taken from the paper (arXiv 2610.02739v1)
- System note: Figure 12, verbatim, added on top of the shared base prompt (App. B).
- Tools pool_generate / pool_next / pool_view / pool_drop / pool_add (App. C); ids assigned on insertion.
- ask() masked at the harness; user questions only via pool_next() (App. B).
- pool_next pops the highest-priority pending item (rank, then insertion order) — Alg. 1 POPTOP.
- Submit only when the pool is empty (Sec. 4); pool must be generated first (Alg. 1 stage order).

## Deviations / Mini-Interact adaptations
1. Base prompt is Mini-Interact's (action costs, patience note, toy demo, no probe_value), not the paper's Fig. 5–6; identical for both methods.
2. Budget: paper uses no action costs. Here pool_next = ask cost (2); pool_generate/view/drop/add = 0; DB/submit costs unchanged.
3. Rejected actions (masked ask, gated submit, pool_next with nothing pending) are not executed and cost WRONG_FORMAT_COST (0.2), like other invalid actions.
4. When the budget is exhausted the harness forces a final submit; the gate is lifted then.
5. A failed submit is not final in Mini-Interact (agent may retry until budget ends); paper: single final submission. Same for both methods.
6. Same max_turns (60) for both methods.
7. No probe_value tool (Mini-Interact lacks it).
8. Pool item ids start at 0. Unranked items get rank 999.
9. Backbone: Qwen3.5-9B (thinking off) agent, GPT-6-luna simulator, both via OpenRouter; paper uses Claude-Opus-4.8 for both.
10. Evaluated on 5 SELF-ANNOTATED references (selfgt/), not official GT.
11. SQLite agent fixes (shared by both methods): real SQL error text; upstream parse_action_arg ported.

## Expansion phase (dataset frozen, batch NOT yet run)
- Frozen subset: data/mini-interact/mini_interact_selfgt17.jsonl (5 original + 12 new; sha256 in checkpoints/selfgt17_frozen.sha256).
  Criteria/validation: selfgt/expansion/EXPANSION_REPORT.md, exclusions.json, expansion_validation.json.
- Paired batch: `bash run_batch.sh <exp_name>` (checks hashes + clean planpool-impl-v1, private DB copies per method,
  both methods concurrently, then batch_report.py -> runs/<exp>/report.md + per_sample.csv). Dry run vs local fake
  server: runs/dryrun_fake_batch17 (17x2 samples, 0 leaks).

## Official dev/test integration (2026-12-12) — self-GT expansion stopped, exp17_v1 NOT run
- Teammate files: data/mini-interact/mini_interact_{dev,test}.jsonl (80/220, official GT, DB-disjoint). Report: splits/INTEGRATION_REPORT.md.
- Dev = development only; test reserved (run_batch.sh needs ALLOW_TEST=1). Pilot ids: splits/dev_pilot10.txt.
- Pilot: SPLIT=dev SELECTION=splits/dev_pilot10.txt bash run_batch.sh pilot10_v1
