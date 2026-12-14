"""Per-sample trace digest for failure analysis (dev only). Prints, per method and sample:
first-submission correctness, every clarification Q/A, submit outcomes, execute errors, pool items.
Usage: python analyze_traces.py <exp_dir> [instance_id ...]"""
import json, os, sys
exp = sys.argv[1]; only = set(sys.argv[2:])
def short(s, n=260): s = " ".join(str(s or "").split()); return s if len(s) <= n else s[:n] + " …"
out = {}
for m in ("baseline", "planpool", "planpool_v1", "planpool_fixed"):
    f = f"{exp}/{m}/results.jsonl"
    if not os.path.exists(f): continue
    for l in open(f):
        r = json.loads(l); od = r["original_data"]; iid = od["instance_id"]
        subs = [t for t in r["interaction_history"] if (t["action"] or "").startswith("submit")]
        real_subs = [t for t in subs if not (t["observation"] or "").startswith("Error: submission rejected")]
        first_ok = bool(real_subs) and ("Correct" in (real_subs[0]["observation"] or "") or "passed" in (real_subs[0]["observation"] or "").lower())
        out.setdefault(iid, {})[m] = dict(success=bool(r["phase1_completed"]), first_submit_correct=first_ok,
                                          n_submits=len(real_subs), n_gate_rejections=len(subs) - len(real_subs))
        if only and iid not in only: continue
        print(f"\n=== {iid} [{m}] success={r['phase1_completed']} turns={r['current_turn']} budget_left={r['remaining_budget']:.1f}/{r['total_budget']:.1f} forced={r['force_submit']} first_submit_correct={first_ok}")
        for t in r["interaction_history"]:
            a = t["action"] or "<unparsed>"; o = t["observation"] or ""
            if a.startswith(("ask", "pool_next")):
                print(f"  T{t['turn']} Q: {short(a, 200)}\n       A: {short(o.split('User' + chr(39) + 's Response:')[-1] if 'Response' in o else o, 300)}")
            elif a.startswith("submit"):
                print(f"  T{t['turn']} SUBMIT -> {short(o, 120)}\n       SQL: {short(a, 400)}")
            elif a.startswith("execute") and "error" in o.lower():
                print(f"  T{t['turn']} EXEC ERROR: {short(o, 160)}")
            elif a.startswith(("pool_generate", "pool_add", "pool_drop")):
                print(f"  T{t['turn']} {short(a, 300)}")
            elif a == "<unparsed>" or o.startswith("Error"):
                print(f"  T{t['turn']} {short(a, 80)} -> {short(o, 160)}")
        if r.get("pool"):
            for it in r["pool"]["items"]:
                print(f"   pool#{it['id']} r{it['rank']} {it['status']}: {short(it['question'], 140)}")
json.dump(out, open(f"{exp}/first_submit.json", "w"), indent=1)
