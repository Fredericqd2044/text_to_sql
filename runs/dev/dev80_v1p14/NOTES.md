# dev80_v1p14: PlanPool-V1 at patience=14

- Reference for comparison: V1 at patience=6 = runs/dev/dev80_hfx1 (not re-run).
- Only change vs reference: patience 6 → 14 (every task's budget +8, verified 80/80: 22–32, mean 26.85).
- Code-version difference vs the reference: agent tree 5742a98 (repo f679b3c) vs 51d69f4 (repo 7cbb277).
  The diff adds the planpool_fixed method (unused here), a 30 s SQL execution timeout (db_utils.py), and
  harness-fix state restore on --resume (unused here). planpool_v1.py and the V1 prompt are unchanged.
- Paired comparison: P6_VS_P14.md (script docs/p6_vs_p14.py).
