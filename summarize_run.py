"""Summarize one run dir: outcome, turns, actions, tokens per model, leakage check.
Usage: python summarize_run.py <run_dir>"""
import glob, json, os, sys

run = sys.argv[1]
recs = [json.loads(l) for l in open(f"{run}/results.jsonl")]
for r in recs:
    od = r["original_data"]
    print(f"== {od['instance_id']}  gt_source={od.get('gt_source', 'public/none')}")
    print(f"success={bool(r['phase1_completed'])} reward={r['last_reward']} turns={r['current_turn']} "
          f"budget_left={r['remaining_budget']:.1f}/{r['total_budget']:.1f} forced_submit={r['force_submit']}")
    counts = {}
    for t in r["interaction_history"]:
        a = (t["action"] or "").split("(")[0].strip() or "<unparsed>"
        counts[a] = counts.get(a, 0) + 1
    print("actions:", counts)
    print("questions_asked_to_user:", counts.get("ask", 0) * (r.get("pool") is None) + counts.get("pool_next", 0),
          "| pool_ops:", {k: v for k, v in counts.items() if k.startswith("pool_")})
    if r.get("pool"):
        for it in r["pool"]["items"]:
            print(f"   pool #{it['id']} rank={it['rank']} {it['status']:8s} phrase={it['phrase']!r} q={it['question'][:110]!r}")

# token usage by role, from the raw per-turn API output files
usage = {}
for f in glob.glob(f"{run}/results.jsonl.*_raw_turn_*.jsonl"):
    role = "agent" if ".agent_raw_" in f else "user_sim"
    for l in open(f):
        u = json.loads(l).get("token_usage") or {}
        d = usage.setdefault(role, [0, 0, 0])
        d[0] += u.get("prompt_tokens", 0); d[1] += u.get("completion_tokens", 0); d[2] += 1
price = {"agent": (0.083, 0.122), "user_sim": (0.10, 0.50)}  # $/1M tokens, OpenRouter list prices
total = 0.0
for role, (i, o, n) in usage.items():
    c = i / 1e6 * price[role][0] + o / 1e6 * price[role][1]; total += c
    print(f"{role}: calls={n} in={i} out={o} est_cost=${c:.4f}")
print(f"est_total=${total:.4f} (list-price estimate; OpenRouter key usage delta is authoritative)")
lat = f"{run}/latency.txt"
if os.path.exists(lat): print(open(lat).read().strip())

# leakage check: reference SQL / clear query must never appear in agent prompts
leak = False
for r in recs:
    od = r["original_data"]
    secrets = [s for s in (od.get("sol_sql") or []) if s] + ([od["query"]] if od.get("query") else [])
    for f in glob.glob(f"{run}/results.jsonl.agent_raw_turn_*.jsonl"):
        for l in open(f):
            p = json.loads(l)["prompt"]
            leak |= any(s in p for s in secrets)
print("LEAK CHECK (sol_sql / clear query in agent prompts):", "LEAKED" if leak else "clean")
