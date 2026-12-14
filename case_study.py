"""Appendix-D-style case studies from real traces (dev only), plus a selection of candidate episodes.
    python case_study.py <exp_dir> <method> [instance_id ...]      > <exp_dir>/CASE_STUDY_<method>.md
Without ids, candidates are chosen automatically: correct episodes whose pool evolved (pool_add or pool_drop after
pool_generate) first, then other correct pool episodes, then failed episodes with pool evolution.
Format follows Appendix D of arXiv 2610.02739v1: task, initial ranked pool Q0..Qk, a Step | Pool Action | Outcome
table, final SQL, outcome. Everything is copied from the trace; nothing is paraphrased. The reference SQL is not shown."""
import ast, json, os, re, sys

exp, M = sys.argv[1].rstrip("/"), sys.argv[2]
if "/test/" in exp: sys.exit("refusing: test split")
want = sys.argv[3:]
T = {json.loads(l)["original_data"]["instance_id"]: json.loads(l) for l in open(f"{exp}/{M}/results.jsonl")}
cell = lambda s, n=400: (" ".join(str(s or "").split())[:n] + ("…" if len(" ".join(str(s or "").split())) > n else "")).replace("|", "\\|")


def steps(r):
    out = []
    for t in r["interaction_history"]:
        a = (t["action"] or "").strip(); o = t["observation"] or ""; name = a.split("(")[0]
        if name in ("pool_generate", "pool_next", "pool_add", "pool_drop", "pool_view", "ask", "submit"):
            out.append((t["turn"], name, a, o, t["budget_after_action"]["remaining_budget"]))
    return out


def s_is(gen, turn): return gen is not None and gen[0] == turn


def evolved(r):
    n = [s[1] for s in steps(r)]
    return "pool_generate" in n and any(x in ("pool_add", "pool_drop") for x in n[n.index("pool_generate"):])


if not want:
    ok = [i for i, r in T.items() if r["phase1_completed"]]
    want = [i for i in ok if evolved(T[i])][:3] + [i for i in ok if not evolved(T[i]) and any(s[1] == "pool_generate" for s in steps(T[i]))][:1]
    want += [i for i, r in T.items() if not r["phase1_completed"] and evolved(r)][:2]

print(f"# Case studies: {M} ({os.path.basename(exp)})\n\nReal traces, copied verbatim (long cells truncated with …). "
      f"Format after Appendix D of the PLANPOOL paper.\n")
for i in want:
    r = T[i]; od = r["original_data"]; S = steps(r)
    print(f"## {i} ({od['selected_database']}) — {'CORRECT' if r['phase1_completed'] else 'WRONG'}; "
          f"{r['current_turn']} turns; budget {r['total_budget'] - r['remaining_budget']:.1f}/{r['total_budget']:.0f} used; forced submit: {bool(r['force_submit'])}\n")
    print(f"**User query (ambiguous):** {cell(od['amb_user_query'], 1200)}\n")
    crit = [a.get("term") for a in od.get("user_query_ambiguity", {}).get("critical_ambiguity", [])] + [a.get("term") for a in od.get("knowledge_ambiguity", [])]
    print(f"**Annotated ambiguities ({len(crit)}):** {', '.join(map(str, crit))}\n")
    gen = next((s for s in S if s[1] == "pool_generate" and s[3].startswith("Pool generated")), None)
    if gen:
        print(f"**Initial ranked pool** (pool_generate at turn {gen[0]}):\n\n```")
        print("\n".join(l for l in gen[3].split("\n") if l.startswith("#") or l.startswith("Next")))
        print("```\n")
    else:
        print("**No pool was generated.**\n")
    print("| Step | Turn | Pool action | Outcome | Budget left |\n|---|---|---|---|---|")
    k = 0
    for turn, name, a, o, b in S:
        if name == "pool_generate" and s_is(gen, turn): continue
        k += 1
        if name == "pool_next":
            m = re.match(r"pool_next\(\) asked item #(\d+)", o)
            ans = o.split("User's Response:", 1)[-1].split("[POOL")[0] if "User's Response:" in o else o
            act = f"pool_next(Q{m.group(1)})" if m else "pool_next()"
            out = f"A: {cell(ans, 300)}"
        elif name == "submit":
            act = "submit"; out = cell(o.split("[SYSTEM")[0], 200)
        elif name == "pool_add":
            act = cell(a, 260); first = o.split("\n")[0]; out = first
        elif name == "pool_drop":
            act = cell(a, 200); out = o.split("\n")[0]
        else:
            act = cell(a, 120); out = cell(o.split("\n")[0], 160)
        print(f"| {k} | {turn} | {act} | {out} | {b:.1f} |")
    pool = r.get("pool") or {}
    if pool.get("items"):
        print("\n**Final pool:**\n\n| id | rank | status | question | answer / drop reason |\n|---|---|---|---|---|")
        for it in pool["items"]:
            print(f"| Q{it['id']} | {it['rank']} | {it['status']} | {cell(it['question'], 220)} | {cell(it.get('answer') or it.get('drop_reason'), 220)} |")
    last = next((s for s in reversed(S) if s[1] == "submit" and not s[3].startswith("Error: submission rejected")), None)
    if last:
        sql = last[2][len('submit('):-1]
        try: sql = ast.literal_eval(sql)
        except Exception: pass
        print(f"\n**Final submitted SQL** (turn {last[0]}):\n\n```sql\n{sql[:3000]}\n```\n")
    print("**Takeaway:** _to be written from the trace above._\n")

