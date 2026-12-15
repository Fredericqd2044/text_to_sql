# test220_v1p14: PlanPool-V1 at patience=14 (220 test questions)

- Reference for comparison: V1 at patience=6 = runs/test/test220_hfx1 (not re-run).
- Only change vs reference: patience 6 → 14 (every task's budget exactly +8, verified 220/220).
- Code-version difference: agent tree 5742a98 (repo f679b3c) vs 51d69f4 (repo 7cbb277): adds the unused
  planpool_fixed method, a 30 s SQL execution timeout, and resume-state restore (unused). V1 prompt unchanged.
- Official correctness labels only; reference SQL not used for diagnosis.
- Paired comparison: P6_VS_P14.md (docs/p6_vs_p14.py).

## Unexpected behaviour (not an implementation change; same code for all pool methods)
- pool_drop 108 calls, but 104 are rejected calls ("item is already answered; only pending items can be dropped"),
  98 of them in 3 tasks (hulushows_15: 42, news_6: 32, fake_8: 24). Rejected pool_drop costs 0 budget, so the agent can repeat
  it until max_turns. Valid drops: 4 (p=6: 8). The raw pool_drop count therefore does NOT indicate more pool adaptation.
- 5 tasks hit max_turns=60 with budget left: fake_8, hulushows_15, news_6 (pool_drop loops), virtual_2 (49 submits
  bounced by the pre-submit check at 0.2 each), mental_10 (malformed execute actions).
