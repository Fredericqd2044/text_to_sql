"""Final test-split report (no reference-SQL diagnosis, no tuning): official accuracy, recall, paired tests,
correct-task lists, harness-fix events, and the matching dev run for context.
    python test_report.py runs/test/<exp> runs/dev/<dev_exp>  > runs/test/<exp>/TEST_RESULTS.md
Needs per_sample.csv (batch_report.py) in both."""
import csv, json, math, os, random, sys
from collections import Counter

T, DV = (p.rstrip("/") for p in sys.argv[1:3])
load = lambda d: {(r["method"], r["instance_id"]): r for r in csv.DictReader(open(f"{d}/per_sample.csv"))}
RT, RD = load(T), load(DV)
methods = [m for m in ("baseline", "planpool", "planpool_v1", "planpool_fixed") if any(k[0] == m for k in RT)]
ids = sorted({k[1] for k in RT}); n = len(ids)
dids = sorted({k[1] for k in RD})
ok = lambda R, m, i: R.get((m, i), {}).get("success") == "1"
fl = lambda x: float(x) if x not in ("", None) else float("nan")


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def mcnemar(b, c):
    m = b + c
    return 1.0 if m == 0 else min(1.0, 2 * sum(math.comb(m, i) for i in range(min(b, c) + 1)) / 2 ** m)


def boot(xa, xb, B=10000, seed=12345):
    rnd = random.Random(seed); k = len(xa); ds = []
    for _ in range(B):
        s = [rnd.randrange(k) for _ in range(k)]; ds.append(sum(xa[i] - xb[i] for i in s) / k)
    ds.sort(); return ds[int(.025 * B)], ds[int(.975 * B)]


def mean_ci(v, B=10000, seed=12345):
    v = [x for x in v if not math.isnan(x)]; rnd = random.Random(seed)
    bs = sorted(sum(rnd.choice(v) for _ in v) / len(v) for _ in range(B))
    return sum(v) / len(v), bs[int(.025 * B)], bs[int(.975 * B)]


print(f"# Test-split results: {os.path.basename(T)} (n={n})\n")
print(open(f"{T}/config.txt").read().strip().replace("\n", "  \n"), "\n")
print("## 1. Execution accuracy (official evaluator)\n\n| method | test (n=%d) [95%% Wilson] | dev (n=%d, %s) |\n|---|---|---|" % (n, len(dids), os.path.basename(DV)))
for m in methods:
    k = sum(ok(RT, m, i) for i in ids); lo, hi = wilson(k, n); kd = sum(ok(RD, m, i) for i in dids)
    print(f"| {m} | **{k}/{n} = {k/n:.1%}** [{lo:.1%}, {hi:.1%}] | {kd}/{len(dids)} = {kd/len(dids):.1%} |")

print("\n## 2. Paired comparisons on test\n\n| A vs B | A only | B only | diff A−B | 95% paired bootstrap | exact McNemar p |\n|---|---|---|---|---|---|")
for a, b in (("planpool", "baseline"), ("planpool_v1", "baseline"), ("planpool_v1", "planpool")):
    xa = [int(ok(RT, a, i)) for i in ids]; xb = [int(ok(RT, b, i)) for i in ids]
    g = sum(1 for p, q in zip(xa, xb) if p and not q); l = sum(1 for p, q in zip(xa, xb) if q and not p)
    lo, hi = boot(xa, xb)
    print(f"| {a} vs {b} | {g} | {l} | {100*(g-l)/n:+.1f} pp | [{100*lo:+.1f}, {100*hi:+.1f}] pp | {mcnemar(g, l):.3f} |")
print("\nThree comparisons, no multiple-comparison correction (Bonferroni α = 0.017).")

print("\n## 3. Ambiguity recall and process metrics (mean per task, test)\n")
print("| metric | " + " | ".join(methods) + " |\n|---|" + "---|" * len(methods))
cells = []
for m in methods:
    mu, lo, hi = mean_ci([fl(RT[(m, i)]["amb_recall"]) for i in ids])
    cells.append(f"**{mu:.3f}** [{lo:.3f}, {hi:.3f}]")
print("| ambiguity recall [95% bootstrap] | " + " | ".join(cells) + " |")
print("| ambiguity recall on dev | " + " | ".join(f"{sum(fl(RD[(m,i)]['amb_recall']) for i in dids)/len(dids):.3f}" for m in methods) + " |")
for lab, col in (("questions answered", "questions"), ("turns", "turns"), ("execute calls", "executes"), ("submits", "submits"),
                 ("budget used", "budget_used"), ("est. cost $ (list)", "est_cost_usd")):
    print(f"| {lab} | " + " | ".join(f"{sum(fl(RT[(m,i)][col]) for i in ids)/n:.3g}" for m in methods) + " |")
for lab, col in (("forced submits", "forced_submit"), ("API errors", "api_error"), ("leaks", "leak")):
    print(f"| {lab} (count) | " + " | ".join(f"{sum(int(fl(RT[(m,i)][col]) or 0) for i in ids)}" for m in methods) + " |")

print("\n## 4. Outcome category (batch_report)\n\n| category | " + " | ".join(methods) + " |\n|---|" + "---|" * len(methods))
for c in sorted({r["failure_category"] for r in RT.values()}):
    print(f"| {c} | " + " | ".join(str(sum(1 for i in ids if RT[(m, i)]['failure_category'] == c)) for m in methods) + " |")

print("\n## 5. Harness-fix events (from traces)\n\n| event | " + " | ".join(methods) + " |\n|---|" + "---|" * len(methods))
ev = {}
for m in methods:
    c = Counter()
    for l in open(f"{T}/{m}/results.jsonl"):
        for e in json.loads(l).get("harness_events", []): c[e.split(":", 1)[1]] += 1
    ev[m] = c
for e in sorted({e for c in ev.values() for e in c}):
    print(f"| {e} | " + " | ".join(str(ev[m][e]) for m in methods) + " |")

print("\n## 6. Correct test tasks\n")
S = {m: {i for i in ids if ok(RT, m, i)} for m in methods}
for m in methods:
    print(f"- **{m}** ({len(S[m])}): {', '.join(sorted(S[m]))}")
print(f"- **all three** ({len(set.intersection(*S.values()))}): {', '.join(sorted(set.intersection(*S.values())))}")
print(f"- **any method**: {len(set.union(*S.values()))}")
for m in methods:
    only = S[m] - set.union(*[S[x] for x in methods if x != m])
    print(f"- only {m} ({len(only)}): {', '.join(sorted(only)) or '—'}")
dbs = Counter(i.rsplit("_", 1)[0] for i in ids)
print("\n### Accuracy by database (test)\n\n| database | n | " + " | ".join(methods) + " |\n|---|---|" + "---|" * len(methods))
for db in sorted(dbs):
    di = [i for i in ids if i.rsplit("_", 1)[0] == db]
    print(f"| {db} | {len(di)} | " + " | ".join(str(sum(ok(RT, m, i) for i in di)) for m in methods) + " |")
