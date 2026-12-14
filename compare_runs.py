"""Compare two finished dev experiments (same tasks, same methods), e.g. before/after the harness fixes.
    python compare_runs.py runs/dev/dev80_v1 runs/dev/dev80_hfx1  > runs/dev/dev80_hfx1/COMPARE_v1.md
Needs per_sample.csv (batch_report.py) in both. Dev split only."""
import csv, json, math, os, random, sys
from collections import Counter

A, B = (p.rstrip("/") for p in sys.argv[1:3])
if "/test/" in A + B: sys.exit("refusing: test split")
na, nb = os.path.basename(A), os.path.basename(B)
load = lambda d: {(r["method"], r["instance_id"]): r for r in csv.DictReader(open(f"{d}/per_sample.csv"))}
RA, RB = load(A), load(B)
methods = [m for m in ("baseline", "planpool", "planpool_v1", "planpool_fixed") if any(k[0] == m for k in RB)]
ids = sorted({k[1] for k in RB})
ok = lambda R, m, i: R.get((m, i), {}).get("success") == "1"
fl = lambda x: float(x) if x not in ("", None) else float("nan")


def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def mcnemar(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c); p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def boot(xs, ys, B=10000, seed=12345):
    rnd = random.Random(seed); n = len(xs); ds = []
    for _ in range(B):
        s = [rnd.randrange(n) for _ in range(n)]
        ds.append(sum(ys[i] - xs[i] for i in s) / n)
    ds.sort(); return ds[int(0.025 * B)], ds[int(0.975 * B)]


def mean(v):
    v = [x for x in v if not math.isnan(x)]; return sum(v) / len(v) if v else float("nan")


print(f"# {nb} vs {na} (n={len(ids)} dev tasks)\n")
print("## Execution accuracy\n\n| method | " + na + " | " + nb + " | change | only " + nb + " | only " + na + " | McNemar p | paired bootstrap 95% CI |\n|---|---|---|---|---|---|---|---|")
for m in methods:
    xa = [int(ok(RA, m, i)) for i in ids]; xb = [int(ok(RB, m, i)) for i in ids]
    ka, kb = sum(xa), sum(xb); n = len(ids)
    gain = sum(1 for a, b in zip(xa, xb) if b and not a); loss = sum(1 for a, b in zip(xa, xb) if a and not b)
    la, ha = wilson(ka, n); lb, hb = wilson(kb, n); lo, hi = boot(xa, xb)
    print(f"| {m} | {ka}/{n} = {ka/n:.1%} [{la:.0%}–{ha:.0%}] | {kb}/{n} = {kb/n:.1%} [{lb:.0%}–{hb:.0%}] | {100*(kb-ka)/n:+.1f} pp | {gain} | {loss} | {mcnemar(gain, loss):.3f} | [{100*lo:+.1f}, {100*hi:+.1f}] pp |")

print(f"\n## Between methods within {nb}\n\n| A vs B | A only | B only | diff | McNemar p |\n|---|---|---|---|---|")
for a, b in (("planpool", "baseline"), ("planpool_v1", "baseline"), ("planpool_v1", "planpool"), ("planpool_fixed", "planpool"), ("planpool_fixed", "baseline"), ("planpool_v1", "planpool_fixed")):
    if a in methods and b in methods:
        g = sum(1 for i in ids if ok(RB, a, i) and not ok(RB, b, i)); l = sum(1 for i in ids if ok(RB, b, i) and not ok(RB, a, i))
        print(f"| {a} vs {b} | {g} | {l} | {100*(g-l)/len(ids):+.1f} pp | {mcnemar(g, l):.3f} |")

print("\n## Correct questions\n")
for m in methods:
    sa = {i for i in ids if ok(RA, m, i)}; sb = {i for i in ids if ok(RB, m, i)}
    print(f"- **{m}** ({nb}, {len(sb)}): {', '.join(sorted(sb)) or '—'}")
    print(f"  - newly correct: {', '.join(sorted(sb - sa)) or '—'}; lost: {', '.join(sorted(sa - sb)) or '—'}")
allb = set.intersection(*[{i for i in ids if ok(RB, m, i)} for m in methods])
anyb = set.union(*[{i for i in ids if ok(RB, m, i)} for m in methods])
anya = set.union(*[{i for i in ids if ok(RA, m, i)} for m in methods])
print(f"- solved by all methods ({nb}): {', '.join(sorted(allb)) or '—'}")
print(f"- solved by any method: {na} {len(anya)} → {nb} {len(anyb)}")

print("\n## Ambiguity recall and process metrics (mean per task)\n")
rows = [("ambiguity recall", "amb_recall"), ("questions answered", "questions"), ("turns", "turns"), ("execute calls", "executes"),
        ("submits", "submits"), ("budget used", "budget_used"), ("forced submit (count)", "forced_submit"), ("est. cost $", "est_cost_usd"),
        ("agent tokens in", "agent_in")]
print("| metric | " + " | ".join(f"{m} {na} → {nb}" for m in methods) + " |\n|---|" + "---|" * len(methods))
for lab, col in rows:
    cells = []
    for m in methods:
        va = [fl(RA[(m, i)][col]) for i in ids if (m, i) in RA]; vb = [fl(RB[(m, i)][col]) for i in ids if (m, i) in RB]
        f = (lambda v: f"{sum(x for x in v if not math.isnan(x)):.0f}") if "count" in lab else (lambda v: f"{mean(v):.3g}")
        cells.append(f"{f(va)} → {f(vb)}")
    print(f"| {lab} | " + " | ".join(cells) + " |")

print("\n## Failure category (batch_report)\n")
cats = sorted({r["failure_category"] for R in (RA, RB) for r in R.values()})
print("| category | " + " | ".join(f"{m} {na} → {nb}" for m in methods) + " |\n|---|" + "---|" * len(methods))
for c in cats:
    print(f"| {c} | " + " | ".join(f"{sum(1 for i in ids if RA.get((m,i),{}).get('failure_category')==c)} → {sum(1 for i in ids if RB.get((m,i),{}).get('failure_category')==c)}" for m in methods) + " |")

print("\n## Harness-fix events in " + nb + " (from traces)\n")
print("| event | " + " | ".join(methods) + " |\n|---|" + "---|" * len(methods))
ev = {}
final_exec = {}
for m in methods:
    c = Counter(); fe = [0, 0]
    for l in open(f"{B}/{m}/results.jsonl"):
        r = json.loads(l)
        for e in r.get("harness_events", []): c[e.split(":", 1)[1]] += 1
        subs = [t for t in r["interaction_history"] if (t["action"] or "").startswith("submit") and not (t["observation"] or "").startswith("Error: submission rejected")]
        if subs:
            fe[1] += 1; o = subs[-1]["observation"] or ""
            if "error" in o.lower() and "failed test case" not in o.lower() and "correct" not in o.lower(): fe[0] += 1
    ev[m] = c; final_exec[m] = fe
for e in sorted({e for c in ev.values() for e in c}):
    print(f"| {e} | " + " | ".join(str(ev[m][e]) for m in methods) + " |")
