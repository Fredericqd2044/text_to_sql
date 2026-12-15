# dev_smoke10_pfix: 10-question smoke test for planpool_fixed (chosen from dev80_hfx1 traces)
All 10: original PLANPOOL made a rejected ask() call. All 8 dev databases. Excludes reference-defective tasks
(insider_1, vaccine_1, vaccine_2, vaccine_7, vaccine_9).
| id | why |
|---|---|
| insider_10 | PP used pool_add x2, 4 pool_next, PP solved |
| archeology_3 | 5 ambiguities, pool_add in PP and V1 (V1 x4), V1 solved |
| vaccine_4 | PP pool_add, 3 pool_next |
| gaming_7 | PP pool_add, 4 pool_next |
| crypto_5 | solved by all methods (control) |
| museum_7 | PP and V1 solved |
| disaster_4 | PP solved, V1 failed |
| alien_5 | 5 ambiguities, 4 pool_next, unsolved |
| vaccine_5 | V1 and baseline solved, PP failed |
| alien_10 | V1 pool_add x4, 5 pool_next, unsolved |
