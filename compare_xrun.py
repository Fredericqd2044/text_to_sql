"""Paired comparison of methods that live in different experiment directories (same dev tasks, same models).
    python compare_xrun.py runs/dev/dev80_pfix1:planpool_fixed runs/dev/dev80_hfx1:baseline runs/dev/dev80_hfx1:planpool \
        runs/dev/dev80_hfx1:planpool_v1 [runs/dev/dev80_v1:planpool ...]
The first spec is the focal method; every other spec is compared against it.
Needs per_sample.csv (batch_report.py) in each directory. Dev split only."""
import csv, math, os, random, sys

specs = [s.rsplit(":", 1) for s in sys.argv[1:]]
if any("/test/" in d for d, _ in specs): sys.exit("refusing: test split")
B = 10000


def label(d, m): return f"{m} [{os.path.basename(d.rstrip('/'))}]"


R = {}
for d, m in specs:
    R[(d, m)] = {r["instance_id"]: r for r in csv.DictReader(open(f"{d.rstrip('/')}/per_sample.csv")) if r["method"] == m}
    if not R[(d, m)]: sys.exit(f"no rows for {m} in {d}")
ids = sorted(set.intersection(*[set(v) for v in R.values()]))
n = len(ids)
if any(len(v) != n for v in R.values()): print(f"> WARNING: task sets differ; using the {n} common tasks\n")


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0, (c - h) / d), min(1, (c + h) / d)


def mcnemar(b, c):
    t = b + c
    if t == 0: return 1.0
    return min(1.0, 2 * sum(math.comb(t, i) for i in range(min(b, c) + 1)) / 2 ** t)


def boot(xs, ys, seed=12345):
    rnd = random.Random(seed); ds = []
    for _ in range(B):
        s = [rnd.randrange(n) for _ in range(n)]
        ds.append(sum(ys[i] - xs[i] for i in s) / n)
    ds.sort(); return ds[int(0.025 * B)], ds[int(0.975 * B) - 1]


def signtest(xs, ys):
    b = sum(y > x for x, y in zip(xs, ys)); c = sum(y < x for x, y in zip(xs, ys)); return b, c, mcnemar(b, c)


acc = {k: [int(v[i]["success"] == "1") for i in ids] for k, v in R.items()}
rec = {k: [float(v[i]["amb_recall"] or 0) for i in ids] for k, v in R.items()}
focal = tuple(specs[0])

print(f"# Cross-run paired comparison (n = {n} dev tasks)\n")
print("## Execution accuracy and ambiguity recall\n\n| method [run] | correct | accuracy [Wilson 95% CI] | mean ambiguity recall [bootstrap 95% CI] |\n|---|---|---|---|")
for k in R:
    a = acc[k]; lo, hi = wilson(sum(a), n)
    rl, rh = boot([0] * n, rec[k])
    print(f"| {label(*k)} | {sum(a)}/{n} | {sum(a)/n:.1%} [{lo:.1%}–{hi:.1%}] | {sum(rec[k])/n:.3f} [{rl:.3f}–{rh:.3f}] |")

print(f"\n## Paired tests: {label(*focal)} vs each reference\n")
print("Accuracy: discordant pairs, exact McNemar p (two-sided), paired bootstrap 95% CI of the difference (focal − reference, B = 10,000, seed 12345).  ")
print("Recall: per-task sign test (exact binomial on tasks where recall differs) and paired bootstrap CI of the mean difference.\n")
print("| reference | focal only ✓ | reference only ✓ | Δ accuracy | McNemar p | 95% CI Δacc | recall ↑ / ↓ tasks | sign-test p | Δ recall | 95% CI Δrecall |\n|---|---|---|---|---|---|---|---|---|---|")
for k in R:
    if k == focal: continue
    xa, xb = acc[k], acc[focal]
    g = sum(b and not a for a, b in zip(xa, xb)); l = sum(a and not b for a, b in zip(xa, xb))
    lo, hi = boot(xa, xb)
    up, dn, ps = signtest(rec[k], rec[focal]); rl, rh = boot(rec[k], rec[focal])
    dr = (sum(rec[focal]) - sum(rec[k])) / n
    print(f"| {label(*k)} | {g} | {l} | {100*(g-l)/n:+.1f} pp | {mcnemar(g, l):.3f} | [{100*lo:+.1f}, {100*hi:+.1f}] pp | {up} / {dn} | {ps:.3f} | {dr:+.3f} | [{rl:+.3f}, {rh:+.3f}] |")

print("\n## Per-task correctness\n")
print("| task | " + " | ".join(label(*k) for k in R) + " |\n|---|" + "---|" * len(R))
for j, i in enumerate(ids):
    if any(acc[k][j] for k in R):
        print(f"| {i} | " + " | ".join("✓" if acc[k][j] else "" for k in R) + " |")
print(f"\nTasks solved by no listed method: {sum(not any(acc[k][j] for k in R) for j in range(n))}/{n}")
