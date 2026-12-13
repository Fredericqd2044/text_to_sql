"""Reproducible 10-sample dev pilot selection (uses ONLY dev data + split_validation.json).
Rules (fixed before any run; no method outcome is used):
  1. eligible = dev samples whose official GT passes the evaluator against itself (excludes the
     3 empty-result date('now') samples), whose GT does not use date('now') (time-dependent), and
     that are not in KNOWN_DEFECTS (disaster_9: its amb_user_query is a verbatim copy of disaster_10's
     in the official release, while its GT/clear query ask something else).
  2. one sample per dev database (8), drawn with random.Random(SEED) from that DB's eligible pool;
  3. 2 more samples chosen greedily to add the most critical-ambiguity types not yet covered
     then preferring databases with fewer picks, then more knowledge ambiguities (remaining ties: same RNG).
Writes splits/dev_pilot10.txt (one instance_id per line) and prints coverage.
"""
import json, os, random, re
from collections import Counter
ROOT = os.path.expanduser("~/nlp-planpool"); SEED = 20261212; N_EXTRA = 2
KNOWN_DEFECTS = {"disaster_9"}
val = json.load(open(f"{ROOT}/splits/split_validation.json"))["samples"]
dev = [json.loads(l) for l in open(f"{ROOT}/data/mini-interact/mini_interact_dev.jsonl")]
def types(r): return {a["type"] for a in r["user_query_ambiguity"].get("critical_ambiguity", [])}
elig = [r for r in dev if val[r["instance_id"]]["evaluator_self_pass"] and r["instance_id"] not in KNOWN_DEFECTS
        and not re.search(r"'now'", " ".join(r["sol_sql"]), re.I)]
rng = random.Random(SEED)
by_db = {}
for r in sorted(elig, key=lambda r: r["instance_id"]): by_db.setdefault(r["selected_database"], []).append(r)
picked = [rng.choice(by_db[db]) for db in sorted(by_db)]
for _ in range(N_EXTRA):
    cov = set().union(*(types(r) for r in picked))
    rest = [r for r in sorted(elig, key=lambda r: r["instance_id"]) if r not in picked]
    rng.shuffle(rest)
    dbc = Counter(p["selected_database"] for p in picked)
    rest.sort(key=lambda r: (-len(types(r) - cov), dbc[r["selected_database"]], -len(r["knowledge_ambiguity"])))  # stable after shuffle
    picked.append(rest[0])
open(f"{ROOT}/splits/dev_pilot10.txt", "w").write("\n".join(r["instance_id"] for r in picked) + "\n")
print(f"eligible {len(elig)}/80 (excluded: {sorted(set(r['instance_id'] for r in dev) - set(r['instance_id'] for r in elig))})")
for r in picked:
    c = r["user_query_ambiguity"].get("critical_ambiguity", []); n = r["user_query_ambiguity"].get("non_critical_ambiguity", [])
    print(f"{r['instance_id']:14s} crit={len(c)} ka={len(r['knowledge_ambiguity'])} types={sorted(types(r))} noncrit={sorted({a['type'] for a in n})} order={r['conditions'].get('order')}")
print("critical types covered:", Counter(t for r in picked for t in types(r)))
print("non-critical types covered:", Counter(a['type'] for r in picked for a in r['user_query_ambiguity'].get('non_critical_ambiguity', [])))
print("all dev critical types:", Counter(t for r in dev for t in types(r)))
