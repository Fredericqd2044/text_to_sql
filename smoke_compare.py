"""Per-question comparison of a smoke run against earlier runs of other methods, with trace replay checks.
    python smoke_compare.py <smoke_exp> <method> <ref_exp> <ref_method> [<ref_method> ...]
e.g. python smoke_compare.py runs/dev/dev10_pfix_smoke planpool_fixed runs/dev/dev80_hfx1 planpool planpool_v1

Replay checks (pool methods): every pool_next asked the item POPTOP would choose at that point; every evaluated
submit happened with a generated pool and nothing pending (or under forced submit); every gate rejection was
justified; recomputed budget == recorded budget."""
import csv, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent"))
import logging; logging.disable(logging.CRITICAL)
from batch_run_bird_interact import planpool as PP
from batch_run_bird_interact.sample_status import SampleStatus

SMOKE, SM = sys.argv[1].rstrip("/"), sys.argv[2]
REF, RMS = sys.argv[3].rstrip("/"), sys.argv[4:]
COST = {"ask": 2, "submit": 3, "execute": 1, "get_schema": 1, "get_all_column_meanings": 1, "get_column_meaning": 0.5,
        "get_all_external_knowledge_names": 0.5, "get_knowledge_definition": 0.5, "get_all_knowledge_definitions": 1,
        "pool_next": 2, "pool_generate": 0, "pool_view": 0, "pool_drop": 0, "pool_add": 0}


def load(exp, m):
    rows = {r["instance_id"]: r for r in csv.DictReader(open(f"{exp}/per_sample.csv")) if r["method"] == m}
    tr = {json.loads(l)["original_data"]["instance_id"]: json.loads(l) for l in open(f"{exp}/{m}/results.jsonl")}
    return rows, tr


def feats(r):
    H = r["interaction_history"]; A = [(t["action"] or "").strip() for t in H]; O = [t["observation"] or "" for t in H]
    n = lambda p: sum(a.startswith(p) for a in A)
    gen_turn = next((t["turn"] for t, a in zip(H, A) if a.startswith("pool_generate")), None)
    pool = r.get("pool") or {}
    return dict(ok=int(bool(r["phase1_completed"])), ask=n("ask("), ask_rej=sum(o.startswith("Error: ask(...)") for o in O),
                gen_turn=gen_turn, gen_items=next((int(g.group(1)) for o in O for g in [re.search(r"^Pool generated\.\nClarification pool: \d+ pending, (\d+) total", o)] if g), 0),
                nxt=n("pool_next"), add=n("pool_add"), drop=n("pool_drop"), view=n("pool_view"),
                gate=sum(o.startswith("Error: submission rejected") and "pre-submit" not in o for o in O),
                bounce=sum(o.startswith("Error: submission rejected (pre-submit") for o in O),
                exe=n("execute("), sub=sum(a.startswith("submit(") and not o.startswith("Error: submission rejected") for a, o in zip(A, O)),
                turns=len(H), forced=int(bool(r["force_submit"])), budget_left=r["remaining_budget"], total=r["total_budget"],
                fmt=sum(o.startswith("Error: Unknown action") for o in O),
                sqlerr=sum(a.startswith("execute(") and ("error" in o.lower()[:80]) for a, o in zip(A, O)),
                timeouts=sum("timed out" in o.lower()[:200] or "query timeout" in o.lower()[:200] for o in O))


def replay(r):
    """Replay pool actions through the real pool engine; return list of problems."""
    probs = []; st = SampleStatus(idx=0, original_data=r["original_data"]); budget = r["total_budget"]; force = False
    for t in r["interaction_history"]:
        a = (t["action"] or "").strip(); o = t["observation"] or ""; name = a.split("(")[0].strip()
        rec = t["budget_after_action"]["remaining_budget"]
        if force and name != "submit":   # main.update_budget: after depletion only the forced submit is charged
            if abs(budget - rec) > 1e-6: probs.append(f"T{t['turn']}: budget changed after depletion ({budget:.1f} -> {rec:.1f})")
            continue
        if name in ("ask", "submit", "pool_next") and o.startswith(("Error: ask(...)", "Error: submission rejected", "Error: no pending pool items", "Error: pool not generated yet. Call")) \
                and not o.startswith("Error: submission rejected (pre-submit"):
            exp_rej = PP.precheck(st, a) if not force else None
            if exp_rej is None or exp_rej.split(".")[0] != o.split(".")[0]:
                probs.append(f"T{t['turn']}: harness rejected {name} but replay says {'ok' if exp_rej is None else exp_rej[:40]}")
            budget -= 0.2
        elif o.startswith("Error: submission rejected (pre-submit"):
            budget -= 0.2
        elif name in PP.LOCAL_POOL_ACTIONS:
            PP.handle_local_action(st, a)
        elif name == "pool_next":
            exp = PP.pending_items(st.pool)[0] if st.pool and PP.pending_items(st.pool) else None
            m = re.match(r"pool_next\(\) asked item #(\d+)", o)
            if not exp or not m or int(m.group(1)) != exp["id"]:
                probs.append(f"T{t['turn']}: pool_next asked {m.group(1) if m else '?'} but POPTOP expects {exp and exp['id']}")
            it = PP.pop_next(st)
            if it is not None and m: PP.record_answer(st, it["id"], o.split("User's Response: ", 1)[-1])
            budget -= COST["pool_next"]
        elif name == "submit":
            if not t["budget_after_action"].get("force_submit") and PP.precheck(st, a) is not None and not force:
                probs.append(f"T{t['turn']}: submit evaluated although the gate should have rejected it")
            budget -= COST["submit"]
        elif name in COST:
            budget -= COST[name]
        elif o.startswith("[SYSTEM NOTE: Budget depleted"):
            pass
        else:
            budget -= 0.2
        if abs(budget - rec) > 1e-6:
            probs.append(f"T{t['turn']}: recomputed budget {budget:.1f} != recorded {rec:.1f} after {name}"); budget = rec
        force = force or t["budget_after_action"].get("force_submit", False)
    return probs


S_rows, S_tr = load(SMOKE, SM)
refs = {m: load(REF, m) for m in RMS}
ids = sorted(S_rows)
methods = [SM] + RMS
src = {SM: (S_rows, S_tr), **refs}
F = {m: {i: feats(src[m][1][i]) for i in ids} for m in methods}
print(f"# Smoke test: {SM} ({os.path.basename(SMOKE)}) vs {', '.join(RMS)} ({os.path.basename(REF)}), n={len(ids)}\n")
print("## Per question\n")
print("| question | method | correct | recall | ask() (rejected) | pool_generate turn | items gen | pool_next | pool_add | pool_drop | gate rej. | pre-submit bounces | execute | SQL errors | evaluated submits | turns | budget used | forced | agent tok in/out |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for i in ids:
    for m in methods:
        f = F[m][i]; row = src[m][0][i]
        print(f"| {i if m == SM else ''} | {m} | {'✓' if f['ok'] else '✗'} | {float(row['amb_recall']):.2f} | {f['ask']} ({f['ask_rej']}) | {f['gen_turn']} | {f['gen_items']} | {f['nxt']} | {f['add']} | {f['drop']} | {f['gate']} | {f['bounce']} | {f['exe']} | {f['sqlerr']} | {f['sub']} | {f['turns']} | {f['total']-f['budget_left']:.1f}/{f['total']:.0f} | {f['forced']} | {int(row['agent_in'])//1000}k/{int(row['agent_out'])//1000}k |")
print("\n## Totals\n\n| metric | " + " | ".join(methods) + " |\n|---|" + "---|" * len(methods))
tot = lambda m, k: sum(F[m][i][k] for i in ids)
for lab, k in (("correct", "ok"), ("ask() calls", "ask"), ("pool_next", "nxt"), ("pool_add", "add"), ("pool_drop", "drop"), ("gate rejections", "gate"),
               ("pre-submit bounces", "bounce"), ("execute", "exe"), ("execute SQL errors", "sqlerr"), ("SQL timeouts seen", "timeouts"),
               ("evaluated submits", "sub"), ("forced submits", "forced"), ("format errors", "fmt"), ("turns", "turns")):
    print(f"| {lab} | " + " | ".join(str(tot(m, k)) for m in methods) + " |")
mean = lambda m, c: sum(float(src[m][0][i][c]) for i in ids) / len(ids)
for lab, c in (("ambiguity recall (mean)", "amb_recall"), ("agent tokens in (mean)", "agent_in"), ("agent tokens out (mean)", "agent_out"),
               ("user-sim tokens in (mean)", "user_in"), ("est. cost $ (list, sum)", "est_cost_usd")):
    vals = [mean(m, c) * (len(ids) if "sum" in lab else 1) for m in methods]
    print(f"| {lab} | " + " | ".join(f"{v:.3f}" if v < 100 else f"{v:,.0f}" for v in vals) + " |")
gen_turns = {m: [F[m][i]["gen_turn"] for i in ids if F[m][i]["gen_turn"]] for m in methods}
print("| pool_generate turn (median) | " + " | ".join(str(sorted(v)[len(v)//2]) if v else "—" for v in gen_turns.values()) + " |")
print("\n## Replay checks (pool ordering, submission gate, budget accounting)\n")
for m in [x for x in methods if x in PP.POOL_METHODS]:   # baseline has no pool / gate
    probs = {i: replay(src[m][1][i]) for i in ids}
    bad = {i: p for i, p in probs.items() if p}
    print(f"- **{m}**: {'all ' + str(len(ids)) + ' traces consistent' if not bad else ''}")
    for i, p in bad.items():
        print(f"  - {i}: " + "; ".join(p[:4]))
