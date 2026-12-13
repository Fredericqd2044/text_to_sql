"""Aggregate report for a run_batch.sh experiment dir (runs/<exp>/<method>/...).
Writes <exp>/per_sample.csv and prints a markdown summary. Reads traces only; never modifies them.

Metrics
  success          phase1_completed (official Mini-Interact evaluator vs SELF-ANNOTATED reference)
  questions        clarification questions that reached the user simulator: ask() (baseline) / pool_next() (PLANPOOL)
  amb_recall       fraction of the task's annotated critical ambiguities (user_query critical + knowledge
                   ambiguities) that the user-simulator ENCODER labelled as addressed (labeled("term")) at least once.
                   Proxy only: the encoder's term mapping is itself an LLM judgement.
  turns, budget_used, forced_submit, format_errors, tokens/cost (list prices), pool op counts
  failure_category heuristic, automatic: see categorize()
"""
import csv, glob, json, os, re, sys
from collections import Counter, defaultdict

PRICE = {"agent": (0.083, 0.122), "user_sim": (0.10, 0.50)}  # $/1M in,out (OpenRouter list)
exp = sys.argv[1]
ROOT = os.path.dirname(os.path.abspath(__file__))
_val = f"{ROOT}/splits/split_validation.json"
_V = json.load(open(_val)) if os.path.exists(_val) else {"samples": {}}
GT_OK = {k: v["evaluator_self_pass"] and k not in _V.get("known_defects", {}) for k, v in _V["samples"].items()}
CFG = open(f"{exp}/config.txt").read() if os.path.exists(f"{exp}/config.txt") else ""
_mt = re.search(r"max_turns=(\d+)", CFG); MAX_TURNS = int(_mt.group(1)) if _mt else 60
methods = sorted(d for d in os.listdir(exp) if os.path.isfile(f"{exp}/{d}/results.jsonl"))

def norm(s): return re.sub(r"\W+", " ", (s or "").lower()).strip()

def categorize(r, acts, asked):
    if r["phase1_completed"]: return "success"
    subs = [t for t in r["interaction_history"] if (t["action"] or "").startswith("submit")]
    if not subs: return "no_submission"
    last = subs[-1]["observation"] or ""
    if last.startswith("Error: submission rejected"): return "submit_blocked_by_pool_gate"
    if "error" in last.lower() and "failed test case" not in last.lower(): return "submit_sql_error"
    if r["force_submit"] or r["remaining_budget"] <= 0: return "wrong_result_budget_exhausted"
    return "wrong_result_no_clarification" if asked == 0 else "wrong_result_after_clarification"

rows = []
for m in methods:
    d = f"{exp}/{m}"
    tok = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    enc_terms = defaultdict(set)
    for f in glob.glob(f"{d}/results.jsonl.*_raw_turn_*.jsonl"):
        role = "agent" if ".agent_raw_" in f else "user_sim"
        for l in open(f):
            j = json.loads(l); u = j.get("token_usage") or {}
            t = tok[j["id"]][role]; t[0] += u.get("prompt_tokens", 0) or 0; t[1] += u.get("completion_tokens", 0) or 0
            if ".user_encoder_raw_" in f:
                for term in re.findall(r'labeled\(\s*["\'](.+?)["\']\s*\)', str(j.get("response") or "")):
                    enc_terms[j["id"]].add(norm(term))
    lat = open(f"{d}/latency.txt").read().strip() if os.path.exists(f"{d}/latency.txt") else ""
    for l in open(f"{d}/results.jsonl"):
        r = json.loads(l); od = r["original_data"]
        acts = Counter((t["action"] or "").split("(")[0].strip() or "<unparsed>" for t in r["interaction_history"])
        asked = acts.get("pool_next", 0) if m.startswith("planpool") else acts.get("ask", 0)
        crit = [a["term"] for a in od["user_query_ambiguity"].get("critical_ambiguity", [])] + [a["term"] for a in od.get("knowledge_ambiguity", [])]
        hit = sum(1 for c in crit if norm(c) in enc_terms[r["idx"]])
        cost = sum(v[0] / 1e6 * PRICE[k][0] + v[1] / 1e6 * PRICE[k][1] for k, v in tok[r["idx"]].items())
        secrets = [s for s in (od.get("sol_sql") or []) if s] + ([od["query"]] if od.get("query") else [])
        # GT text in an agent prompt counts as a leak unless the agent itself wrote it in an earlier response
        turns = []
        for f in glob.glob(f"{d}/results.jsonl.agent_raw_turn_*.jsonl"):
            k = int(re.search(r"_turn_(\d+)\.jsonl$", f).group(1))
            for x in open(f):
                j = json.loads(x)
                if j["id"] == r["idx"]: turns.append((k, j["prompt"], str(j.get("response") or "")))
        turns.sort(key=lambda z: z[0]); written = ""; leak = False
        for k, pr, resp in turns:
            leak |= any(s in pr and s not in written for s in secrets)
            written += resp
        # stricter check on the turn-1 prompt (contains no agent-written SQL yet): any 40-char GT window
        t1 = f"{d}/results.jsonl.agent_raw_turn_1.jsonl"
        if os.path.exists(t1):
            wn = lambda z: re.sub(r"\s+", " ", z).strip().lower()
            for x in open(t1):
                j = json.loads(x)
                if j["id"] != r["idx"]: continue
                pr = wn(j["prompt"])
                for sq in (od.get("sol_sql") or []):
                    g = wn(sq); leak |= any(g[k:k + 40] in pr for k in range(0, max(1, len(g) - 40), 20))
        API_MARK = ("Exception during processing", "No response from agent model", "Missing response field",
                    "User response generation failed", "Missing decoder response field", "APIStatusError")
        api_err = any(any(k in str(t.get(x) or "") for k in API_MARK for x in ("action", "observation")) for t in r["interaction_history"])
        pool = r.get("pool") or {}
        rows.append(dict(method=m, instance_id=od["instance_id"], db=od["selected_database"],
            gt_source=od.get("gt_source", "OFFICIAL"), confidence=od.get("selfgt_confidence", ""),
            gt_evaluable=int(GT_OK.get(od["instance_id"], True)) if od.get("gt_source") is None else 1, success=int(bool(r["phase1_completed"])),
            questions=asked, n_crit_amb=len(crit), amb_recall=round(hit / len(crit), 3) if crit else "",
            turns=r["current_turn"], budget_used=round(r["total_budget"] - r["remaining_budget"], 1), total_budget=r["total_budget"],
            forced_submit=int(bool(r["force_submit"])), submits=acts.get("submit", 0), executes=acts.get("execute", 0),
            format_errors=acts.get("<unparsed>", 0),
            pool_generate=acts.get("pool_generate", 0), pool_next=acts.get("pool_next", 0), pool_view=acts.get("pool_view", 0),
            pool_drop=acts.get("pool_drop", 0), pool_add=acts.get("pool_add", 0), pool_items=len(pool.get("items", [])),
            agent_in=tok[r["idx"]]["agent"][0], agent_out=tok[r["idx"]]["agent"][1],
            user_in=tok[r["idx"]]["user_sim"][0], user_out=tok[r["idx"]]["user_sim"][1], est_cost_usd=round(cost, 5),
            failure_category="INVALID_api_error" if api_err else (("max_turns_reached" if r["current_turn"] >= MAX_TURNS else "INCOMPLETE_run_stopped") if not r["task_finished"] else categorize(r, acts, asked)),
            api_error=int(api_err), finished=int(bool(r["task_finished"])), leak=int(leak), method_wall_clock=lat))

_csv = f"{exp}/per_sample.csv"
if not os.path.exists(_csv) or os.environ.get("REPORT_OVERWRITE") == "1":   # never silently rewrite a finished run
    with open(_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

srcs = sorted({r["gt_source"] for r in rows})
print(f"# Batch report: {os.path.basename(exp)}\n\n```\n{CFG.strip()}\n```\n")
print(f"Reference source: {', '.join(srcs)}" + (" (teammate-provided official Mini-Interact GT)" if srcs == ["OFFICIAL"] else " (NOT official GT)"))
print("gt_evaluable=0 marks samples whose GT the official evaluator cannot pass against itself, or known data defects (splits/split_validation.json); "
      "success is reported on all samples and on the evaluable subset. Per-sample rows: per_sample.csv\n")
print("| metric | " + " | ".join(methods) + " |\n|---|" + "---|" * len(methods))
def agg(m, f):
    R = [r for r in rows if r["method"] == m]; return f(R) if R else "-"
mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")
for name, f in [
    ("n", lambda R: len(R)),
    ("INVALID (API error in trace) / stopped early", lambda R: f"{sum(r['api_error'] for r in R)} / {sum(1 for r in R if r['failure_category'] == 'INCOMPLETE_run_stopped')}"),
    ("ended at max_turns", lambda R: sum(1 for r in R if r['failure_category'] == 'max_turns_reached')),
    ("success rate", lambda R: f"{mean([r['success'] for r in R]):.3f} ({sum(r['success'] for r in R)})"),
    ("success rate (GT-evaluable only)", lambda R: f"{mean([r['success'] for r in R if r['gt_evaluable']]):.3f} (n={sum(r['gt_evaluable'] for r in R)})"),
    ("mean questions to user", lambda R: f"{mean([r['questions'] for r in R]):.2f}"),
    ("mean ambiguity recall (encoder proxy)", lambda R: f"{mean([r['amb_recall'] for r in R if r['amb_recall'] != '']):.3f}"),
    ("mean turns", lambda R: f"{mean([r['turns'] for r in R]):.1f}"),
    ("mean budget used", lambda R: f"{mean([r['budget_used'] for r in R]):.1f}"),
    ("forced submits", lambda R: sum(r['forced_submit'] for r in R)),
    ("format errors (total)", lambda R: sum(r['format_errors'] for r in R)),
    ("tokens agent in/out", lambda R: f"{sum(r['agent_in'] for r in R)}/{sum(r['agent_out'] for r in R)}"),
    ("tokens user-sim in/out", lambda R: f"{sum(r['user_in'] for r in R)}/{sum(r['user_out'] for r in R)}"),
    ("est. cost USD (list price)", lambda R: f"{sum(r['est_cost_usd'] for r in R):.4f}"),
    ("wall clock", lambda R: R[0]["method_wall_clock"]),
    ("pool ops gen/next/view/drop/add", lambda R: "/".join(str(sum(r[k] for r in R)) for k in ["pool_generate", "pool_next", "pool_view", "pool_drop", "pool_add"])),
    ("LEAKS (must be 0)", lambda R: sum(r['leak'] for r in R)),
]:
    print(f"| {name} | " + " | ".join(str(agg(m, f)) for m in methods) + " |")
if any(r["api_error"] or r["failure_category"] == "INCOMPLETE_run_stopped" for r in rows):
    print("\n**WARNING: some samples hit API errors or did not finish; the metrics above include them. Do not interpret as method results.**")
print("\n## Failure categories (heuristic)\n")
for m in methods:
    print(f"- {m}: " + ", ".join(f"{k}={v}" for k, v in Counter(r['failure_category'] for r in rows if r['method'] == m).most_common()))
if len(methods) == 2:
    a, b = methods
    S = {(r["method"], r["instance_id"]): r["success"] for r in rows}
    ids = sorted({r["instance_id"] for r in rows})
    both = [i for i in ids if (a, i) in S and (b, i) in S]
    print(f"\n## Paired outcomes ({a} vs {b}, n={len(both)})\n")
    for x, y, lab in [(1, 1, "both succeed"), (1, 0, f"only {a}"), (0, 1, f"only {b}"), (0, 0, "both fail")]:
        L = [i for i in both if S[(a, i)] == x and S[(b, i)] == y]
        print(f"- {lab}: {len(L)} {L}")
