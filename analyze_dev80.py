"""Full-dev analysis for a run_batch.sh experiment (read-only; dev split only).

    python analyze_dev80.py runs/dev/<exp> [--subsets splits/dev_pilot10.txt]   > <exp>/ANALYSIS_AUTO.md

Requires <exp>/per_sample.csv (batch_report.py). Uses the reference SQL ONLY for post-hoc
diagnosis of finished runs (never fed back to any agent). Refuses to run on the test split.

Sections
  1 accuracy per subset (all / pilot10 / rest70; + GT-evaluable) with Wilson 95% CI
  2 paired comparisons: discordant pairs, exact McNemar p, paired-bootstrap 95% CI of the difference
  3 recall, clarification quality, tool use, budget, tokens, cost (list price + actual billed apportioned)
  4 final-SQL diagnosis vs reference (executed read-only): error / schema-grounding / empty / shape / values
  5 clarification-to-SQL transfer and V2-addressable failure patterns
"""
import csv, json, math, os, random, re, sqlite3, sys, time
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
exp = sys.argv[1].rstrip("/")
if "/test/" in exp or os.path.basename(os.path.dirname(exp)) == "test":
    sys.exit("refusing: analysis of the held-out test split is not allowed here")
PILOT = set(l.strip() for l in open(f"{ROOT}/splits/dev_pilot10.txt") if l.strip())
rows = list(csv.DictReader(open(f"{exp}/per_sample.csv")))
methods = [m for m in ("baseline", "planpool", "planpool_v1", "planpool_fixed") if any(r["method"] == m for r in rows)]
DS = {json.loads(l)["instance_id"]: json.loads(l) for l in open(f"{exp}/dataset.jsonl")}
ids = list(DS)
S = {(r["method"], r["instance_id"]): r for r in rows}
import hashlib
for line in open(f"{ROOT}/checkpoints/dev_categories.sha256"):
    h, fn = line.split()
    if hashlib.sha256(open(f"{ROOT}/{fn}", "rb").read()).hexdigest() != h: sys.exit(f"frozen category file changed: {fn}")
CAT = json.load(open(f"{ROOT}/splits/dev_categories.json"))
TRACE = {}
for m in methods:
    for l in open(f"{exp}/{m}/results.jsonl"):
        r = json.loads(l); TRACE[(m, r["original_data"]["instance_id"])] = r

SUBSETS = {"all": ids, "pilot10": [i for i in ids if i in PILOT], "rest70": [i for i in ids if i not in PILOT]}
SUBSETS = {k: v for k, v in SUBSETS.items() if v}
rnd = random.Random(12345); B = 10000

def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - h) / d), min(1.0, (c + h) / d))

def mcnemar_exact(b, c):
    n = b + c
    if n == 0: return 1.0
    k = min(b, c); p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)

def boot_diff(xa, xb):
    n = len(xa); ds = []
    for _ in range(B):
        idx = [rnd.randrange(n) for _ in range(n)]
        ds.append(sum(xa[i] - xb[i] for i in idx) / n)
    ds.sort(); return ds[int(0.025 * B)], ds[int(0.975 * B) - 1]

def boot_mean(x):
    n = len(x); ms = sorted(sum(x[rnd.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return ms[int(0.025 * B)], ms[int(0.975 * B) - 1]

f = lambda m, i, k: float(S[(m, i)][k] or 0)
out = []; P = out.append
P(f"# Automatic analysis: {os.path.basename(exp)}\n")
P(f"methods: {', '.join(methods)}; n={len(ids)}; bootstrap B={B}, seed 12345. "
  "Success = official evaluator (phase1_completed). Reference SQL used only for post-hoc diagnosis.\n")

# 1 accuracy
P("## 1. Execution accuracy\n")
P("| subset | n | " + " | ".join(methods) + " |"); P("|---|---|" + "---|" * len(methods))
for sname, sids in SUBSETS.items():
    for ev in (False, True):
        use = [i for i in sids if not ev or S[(methods[0], i)]["gt_evaluable"] == "1"]
        if not use: continue
        cells = []
        for m in methods:
            k = sum(int(f(m, i, "success")) for i in use); lo, hi = wilson(k, len(use))
            cells.append(f"{k}/{len(use)} = {k/len(use):.3f} [{lo:.2f}, {hi:.2f}]")
        P(f"| {sname}{' (GT-evaluable)' if ev else ''} | {len(use)} | " + " | ".join(cells) + " |")
P("\n95% Wilson intervals.\n")

# 2 paired
P("## 2. Paired comparisons (same tasks)\n")
P("| subset | A vs B | A only | B only | both | neither | diff A−B [95% paired bootstrap] | exact McNemar p |")
P("|---|---|---|---|---|---|---|---|")
pairs = [(a, b) for k, a in enumerate(methods) for b in methods[k + 1:]]
pairs = [(b, a) if a == "baseline" else (a, b) for a, b in pairs]
pairs = [("planpool_v1", "planpool") if p == ("planpool", "planpool_v1") else p for p in pairs]
for sname, sids in SUBSETS.items():
    for a, b in pairs:
        xa = [int(f(a, i, "success")) for i in sids]; xb = [int(f(b, i, "success")) for i in sids]
        ao = sum(x and not y for x, y in zip(xa, xb)); bo = sum(y and not x for x, y in zip(xa, xb))
        both = sum(x and y for x, y in zip(xa, xb)); nei = len(sids) - ao - bo - both
        lo, hi = boot_diff(xa, xb)
        P(f"| {sname} | {a} vs {b} | {ao} | {bo} | {both} | {nei} | {(sum(xa)-sum(xb))/len(sids):+.3f} [{lo:+.3f}, {hi:+.3f}] | {mcnemar_exact(ao, bo):.3f} |")
P("\nNo multiple-comparison correction; three pairwise tests per subset. The all-80 rows are primary.\n")

# 3 process metrics
def answers(r, m):
    """(question, answer) pairs that reached the user simulator."""
    qa = []
    for t in r["interaction_history"]:
        a = t.get("action") or ""; o = t.get("observation") or ""
        if (m == "baseline" and a.startswith("ask(")) or (m != "baseline" and a.startswith("pool_next")):
            if o.startswith("Error"): continue
            mm = re.search(r"<s>(.*?)</s>", o, re.S); qa.append((a, mm.group(1) if mm else o))
    if m != "baseline":
        items = [it for it in (r.get("pool") or {}).get("items", []) if it.get("status") == "answered"]
        qa = [(it["question"], qa[k][1] if k < len(qa) else "") for k, it in enumerate(items)] if items else qa
    return qa

FORMULA_Q = re.compile(r"formula|calculat|comput|how (is|are|should|do) .* (measured|derived|determined)", re.I)
NONINFO_A = re.compile(r"^\s*(un)?labeled\(", re.I)
P("## 3. Process metrics (all tasks in this run)\n")
metric_rows = defaultdict(dict)
for m in methods:
    R = [S[(m, i)] for i in ids]; T = [TRACE[(m, i)] for i in ids]
    rec = [float(r["amb_recall"]) for r in R if r["amb_recall"] not in ("", "nan")]
    lo, hi = boot_mean(rec)
    qas = [answers(t, m) for t in T]; nq = sum(len(q) for q in qas)
    acts = [[(h.get("action") or "") for h in t["interaction_history"]] for t in T]
    obs = [[(h.get("observation") or "") for h in t["interaction_history"]] for t in T]
    exec_err = Counter()
    for A, O in zip(acts, obs):
        for a, o in zip(A, O):
            if a.startswith(("execute", "submit")) and ("error" in o[:300].lower()) and "failed test case in Phase" not in o[:120]:
                exec_err["schema" if re.search(r"no such (column|table)|ambiguous column", o) else "other"] += 1
    adds = [[a for a in A if a.startswith("pool_add")] for A in acts]
    mr = metric_rows[m]
    mr["mean ambiguity recall [95% CI]"] = f"{sum(rec)/len(rec):.3f} [{lo:.3f}, {hi:.3f}]"
    mr["questions answered / task"] = f"{nq/len(T):.2f}"
    mr["formula/calculation questions (share)"] = f"{sum(bool(FORMULA_Q.search(q)) for qa in qas for q,_ in qa)} ({sum(bool(FORMULA_Q.search(q)) for qa in qas for q,_ in qa)/max(nq,1):.2f})"
    mr["non-informative answers (labeled()/unlabeled())"] = str(sum(bool(NONINFO_A.match(a)) for qa in qas for _, a in qa))
    mr["runs attempting disabled ask"] = "-" if m == "baseline" else str(sum(any(a.startswith("ask(") for a in A) for A in acts))
    mr["pool_add total / duplicate"] = "-" if m == "baseline" else f"{sum(map(len, adds))} / {sum(len(x)-len(set(x)) for x in adds)}"
    mr["pool_drop total"] = "-" if m == "baseline" else str(sum(a.startswith("pool_drop") for A in acts for a in A))
    first_gen = [next((k + 1 for k, a in enumerate(A) if a.startswith("pool_generate")), None) for A in acts]
    fg = [x for x in first_gen if x]; mr["first pool_generate turn (mean)"] = "-" if m == "baseline" else (f"{sum(fg)/len(fg):.1f}" if fg else "never")
    mr["execute calls / task"] = f"{sum(a.startswith('execute') for A in acts for a in A)/len(T):.1f}"
    mr["SQL errors: schema-grounding / other"] = f"{exec_err['schema']} / {exec_err['other']}"
    mr["shell-quote-mangled SQL"] = str(sum(1 for A in acts for a in A if a.startswith(("submit", "execute")) and ("'\"'\"'" in a or "'\\''" in a)))
    mr["mean turns"] = f"{sum(f(m,i,'turns') for i in ids)/len(ids):.1f}"
    mr["mean budget used / total"] = f"{sum(f(m,i,'budget_used') for i in ids)/len(ids):.1f} / {sum(f(m,i,'total_budget') for i in ids)/len(ids):.1f}"
    mr["forced submit (budget exhausted)"] = str(sum(int(f(m, i, "forced_submit")) for i in ids))
    mr["no submission"] = str(sum(S[(m, i)]["failure_category"] == "no_submission" for i in ids))
    mr["ended at max_turns"] = str(sum(S[(m, i)]["failure_category"] == "max_turns_reached" for i in ids))
    mr["agent tokens in / out (M)"] = f"{sum(f(m,i,'agent_in') for i in ids)/1e6:.2f} / {sum(f(m,i,'agent_out') for i in ids)/1e6:.3f}"
    mr["user-sim tokens in / out (M)"] = f"{sum(f(m,i,'user_in') for i in ids)/1e6:.2f} / {sum(f(m,i,'user_out') for i in ids)/1e6:.3f}"
    mr["_list_cost"] = sum(f(m, i, "est_cost_usd") for i in ids)
guard = open(f"{exp}/budget_guard.log").read() if os.path.exists(f"{exp}/budget_guard.log") else ""
kd = re.findall(r"key_delta=\$([\d.]+)", guard); billed = float(kd[-1]) if kd else None
tot_list = sum(metric_rows[m]["_list_cost"] for m in methods)
for m in methods:
    lc = metric_rows[m].pop("_list_cost")
    metric_rows[m]["cost: list-price estimate"] = f"${lc:.3f} (${lc/len(ids):.4f}/task)"
    metric_rows[m]["cost: actual billed (apportioned by list share)"] = f"${billed*lc/tot_list:.3f}" if billed is not None and tot_list else "n/a"
P("| metric | " + " | ".join(methods) + " |"); P("|---|" + "---|" * len(methods))
for k in metric_rows[methods[0]]:
    P(f"| {k} | " + " | ".join(metric_rows[m][k] for m in methods) + " |")
P(f"\nActual billed total (OpenRouter key usage delta): {'$%.3f' % billed if billed is not None else 'n/a'}. "
  "The methods run concurrently on one key, so per-method actual cost is apportioned by list-price share.\n")

P("### Key metrics by subset\n")
P("| subset | method | recall | questions/task | forced submit | no submission | mean turns | list cost |"); P("|---|---|---|---|---|---|---|---|")
for sname, sids in SUBSETS.items():
    for m in methods:
        rec = [float(S[(m, i)]["amb_recall"] or 0) for i in sids]
        P(f"| {sname} | {m} | {sum(rec)/len(rec):.3f} | {sum(f(m,i,'questions') for i in sids)/len(sids):.2f} | "
          f"{sum(int(f(m,i,'forced_submit')) for i in sids)} | {sum(S[(m,i)]['failure_category']=='no_submission' for i in sids)} | "
          f"{sum(f(m,i,'turns') for i in sids)/len(sids):.1f} | ${sum(f(m,i,'est_cost_usd') for i in sids):.3f} |")
P("")

# 4 final-SQL diagnosis
def run_sql(db, sql, timeout=20):
    p = f"{ROOT}/data/mini-interact/{db}/{db}_template.sqlite"
    c = sqlite3.connect(f"file:{p}?mode=ro&immutable=1", uri=True)
    t0 = time.time(); c.set_progress_handler(lambda: int(time.time() - t0 > timeout), 10000)
    try:
        cur = c.execute(sql); rows = cur.fetchall(); return [d[0] for d in cur.description or []], rows, None
    except Exception as e: return None, None, str(e)
    finally: c.close()

def unquote(a):
    s = re.sub(r"^submit\(", "", a.strip()); s = re.sub(r"\)\s*$", "", s).strip()
    for q in ('"""', "'''", '"', "'"):
        if s.startswith(q) and s.endswith(q) and len(s) >= 2 * len(q): s = s[len(q):-len(q)]; break
    return s.replace("\\'", "'").replace('\\"', '"').replace("\\n", "\n")

def rnd_row(r): return tuple(round(v, 2) if isinstance(v, float) else (v.strip() if isinstance(v, str) else v) for v in r)
GT_CACHE = {}
DIAG = {}
for (m, i), r in TRACE.items():
    d = DS[i]; db = d["selected_database"]
    if r["phase1_completed"]: DIAG[(m, i)] = ("success", None); continue
    subs = [h for h in r["interaction_history"] if (h.get("action") or "").startswith("submit")]
    if not subs: DIAG[(m, i)] = ("no_submission", None); continue
    if (subs[-1].get("observation") or "").startswith("Error: submission rejected"):
        DIAG[(m, i)] = ("blocked_by_pool_gate", None); continue
    sql = unquote(subs[-1]["action"])
    if i not in GT_CACHE:
        gt = d["sol_sql"][0] if isinstance(d["sol_sql"], list) else d["sol_sql"]
        GT_CACHE[i] = (gt, run_sql(db, gt))
    gt, (gc, gr, ge) = GT_CACHE[i]
    pc, pr, pe = run_sql(db, sql)
    if pe:
        cat = "sql_error_schema_grounding" if re.search(r"no such (column|table)|ambiguous column", pe) else "sql_error_syntax_other"
    elif ge: cat = "gt_not_executable_here"
    elif len(pr) == 0 and len(gr) > 0: cat = "empty_result"
    elif len(pc) != len(gc): cat = "output_column_count_mismatch"
    elif len(pr) != len(gr): cat = "row_count_mismatch"
    else:
        cat = "value_mismatch_same_shape"
        if Counter(map(rnd_row, pr)) == Counter(map(rnd_row, gr)): cat = "same_rowset_rejected_by_evaluator(order/format)"
    DIAG[(m, i)] = (cat, sql)
P("## 4. Final-submission diagnosis vs reference (executed read-only on pristine DB templates)\n")
cats = sorted({c for c, _ in DIAG.values()}, key=lambda c: (c != "success", c))
P("| category | " + " | ".join(methods) + " |"); P("|---|" + "---|" * len(methods))
for c in cats: P(f"| {c} | " + " | ".join(str(sum(DIAG[(m, i)][0] == c for i in ids)) for m in methods) + " |")
P("\nHeuristic: rows rounded to 2 decimals, compared as multisets; the official evaluator's success label is authoritative. "
  "Schema grounding = 'no such column/table' or ambiguous column.\n")

# 5 transfer + V2-addressable
def schema_cols(db):
    txt = open(f"{ROOT}/data/mini-interact/{db}/{db}_schema.txt").read().lower()
    return set(re.findall(r"\b[a-z_][a-z0-9_]{3,}\b", txt))
SC = {}
def toks(s, cols):
    s = (s or "").lower()
    nums = {re.sub(r"\.0+$", "", x) for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", s)}
    idents = set(re.findall(r"\b[a-z_][a-z0-9_]{3,}\b", s)) & cols
    return nums | idents
P("## 5. Clarification→SQL transfer and V2-addressable failures\n")
P("Relevant fact = a number or schema identifier that the user simulator stated in an answer, that is absent from the initial "
  "question, and that occurs in the reference SQL. Transferred = it also occurs in the agent's final submitted SQL. "
  "Lost = obtained from the user but missing from the final SQL. Lexical proxy, so it can't see facts that were paraphrased.\n")
P("| metric | " + " | ".join(methods) + " |"); P("|---|" + "---|" * len(methods))
LOST = {}; NQA = {}
tr = defaultdict(lambda: Counter()); v2 = defaultdict(Counter); lost_examples = defaultdict(list)
for m in methods:
    for i in ids:
        d = DS[i]; db = d["selected_database"]; SC.setdefault(db, schema_cols(db)); cols = SC[db]
        r = TRACE[(m, i)]; qa = answers(r, m)
        gt = d["sol_sql"][0] if isinstance(d["sol_sql"], list) else d["sol_sql"]
        q0 = toks(d.get("amb_user_query", ""), cols)
        got = set().union(*[toks(a, cols) for _, a in qa]) if qa else set()
        rel = (got & toks(gt, cols)) - q0
        cat, sql = DIAG[(m, i)]
        final = toks(sql, cols) if sql else (toks(unquote([h for h in r["interaction_history"] if (h.get("action") or "").startswith("submit")][-1]["action"]), cols) if r["phase1_completed"] and any((h.get("action") or "").startswith("submit") for h in r["interaction_history"]) else set())
        lost = rel - final
        LOST[(m, i)] = bool(lost and sql); NQA[(m, i)] = len(qa)
        tr[m]["relevant"] += len(rel); tr[m]["transferred"] += len(rel & final); tr[m]["runs_with_relevant"] += bool(rel)
        if cat != "success":
            tr[m]["failed"] += 1
            flags = []
            if lost and sql: flags.append("lost_clarified_fact")
            if cat == "output_column_count_mismatch": flags.append("output_mismatch")
            if cat == "empty_result": flags.append("empty_result")
            for fl in flags: v2[m][fl] += 1
            if flags: v2[m]["any_V2_addressable"] += 1
            elif cat in ("no_submission", "blocked_by_pool_gate"): v2[m]["not_addressable:no_submission"] += 1
            elif cat.startswith("sql_error"): v2[m]["not_addressable:sql_error"] += 1
            elif not qa: v2[m]["not_addressable:no_clarification"] += 1
            else: v2[m]["not_addressable:other_wrong_result"] += 1
            if lost and sql and len(lost_examples[m]) < 12: lost_examples[m].append(f"{i}: lost {sorted(lost)[:6]}")
for k in ("runs_with_relevant", "relevant", "transferred"):
    P(f"| {k} | " + " | ".join(str(tr[m][k]) for m in methods) + " |")
P("| transfer rate | " + " | ".join(f"{tr[m]['transferred']/max(tr[m]['relevant'],1):.2f}" for m in methods) + " |")
P("| failed runs | " + " | ".join(str(tr[m]["failed"]) for m in methods) + " |")
for k in ("any_V2_addressable", "lost_clarified_fact", "output_mismatch", "empty_result",
          "not_addressable:sql_error", "not_addressable:no_submission", "not_addressable:no_clarification", "not_addressable:other_wrong_result"):
    P(f"| {k} | " + " | ".join(f"{v2[m][k]} ({v2[m][k]/max(tr[m]['failed'],1):.0%})" for m in methods) + " |")
P("\nV2-addressable = a failed run with ≥1 lost clarified fact, an output-column-count mismatch, or an empty result. "
  "These are the three things the ledger plus pre-submit check target; a run can carry several flags. "
  "This is an upper bound on what V2 could fix, not a prediction.\n")
for m in methods:
    if lost_examples[m]: P(f"- {m} lost-fact examples: " + "; ".join(lost_examples[m]))

# 6 subgroups (frozen categories)
P("\n## 6. Subgroup accuracy (pre-registered categories; exploratory)\n")
DIMS = [("ambiguity_bin", "ambiguity count"), ("ambiguity_group", "ambiguity type"), ("clarification_requirement", "formula items to obtain"),
        ("sql_bin", "SQL complexity"), ("db_bin", "DB complexity")]
for sname in [k for k in ("all", "rest70") if k in SUBSETS]:
    sids = SUBSETS[sname]
    P(f"\n### {sname} (n={len(sids)})\n")
    P("| dimension | group | n | " + " | ".join(methods) + " | " + " | ".join(f"{m}−baseline [95% CI]" for m in methods if m != "baseline") + " |")
    P("|---|---|---|" + "---|" * (2 * len(methods) - 1))
    for dim, lab in DIMS:
        for g in sorted({CAT[i][dim] for i in sids}):
            gi = [i for i in sids if CAT[i][dim] == g]
            accs = []
            for m in methods:
                k = sum(int(f(m, i, "success")) for i in gi); lo, hi = wilson(k, len(gi)); accs.append(f"{k} ({k/len(gi):.2f} [{lo:.2f},{hi:.2f}])")
            diffs = []
            for m in methods:
                if m == "baseline" or "baseline" not in methods: continue
                xa = [int(f(m, i, "success")) for i in gi]; xb = [int(f("baseline", i, "success")) for i in gi]
                lo, hi = boot_diff(xa, xb); diffs.append(f"{(sum(xa)-sum(xb))/len(gi):+.2f} [{lo:+.2f},{hi:+.2f}]")
            P(f"| {lab} | {g} | {len(gi)} | " + " | ".join(accs) + " | " + " | ".join(diffs) + " |")
    if "baseline" in methods and len(methods) > 1:
        pass
P("\nSmall cells give wide intervals. Treat subgroup differences as hypothesis-generating, not as findings.\n")

# 7 discordant tasks
P("## 7. Paired success/failure (task lists)\n")
for a, b in pairs:
    for sname in [k for k in ("pilot10", "rest70") if k in SUBSETS]:
        sids = SUBSETS[sname]
        ao = [i for i in sids if int(f(a, i, "success")) and not int(f(b, i, "success"))]
        bo = [i for i in sids if int(f(b, i, "success")) and not int(f(a, i, "success"))]
        P(f"- **{sname}, {a} ✓ / {b} ✗ ({len(ao)})**: {', '.join(ao) or '—'}")
        P(f"- **{sname}, {b} ✓ / {a} ✗ ({len(bo)})**: {', '.join(bo) or '—'}")
allfail = [i for i in ids if not any(int(f(m, i, "success")) for m in methods)]
allok = [i for i in ids if all(int(f(m, i, "success")) for m in methods)]
P(f"\nNon-discriminative tasks: all methods fail {len(allfail)}, all succeed {len(allok)}, discriminative {len(ids)-len(allfail)-len(allok)}.\n")
P("| dimension | group | all-fail / n |"); P("|---|---|---|")
for dim, lab in DIMS:
    for g in sorted({CAT[i][dim] for i in ids}):
        gi = [i for i in ids if CAT[i][dim] == g]; P(f"| {lab} | {g} | {sum(i in allfail for i in gi)} / {len(gi)} |")

# 8 failure taxonomy
P("\n## 8. Failure taxonomy (one primary cause per failed run, in precedence order)\n")
P("1. **budget exhaustion**: no submission (budget or turns ran out). "
  "2. **tool usage**: final submit blocked by the pool gate. "
  "3. **schema grounding**: final SQL fails with no such column/table or an ambiguous column. "
  "4. **SQL generation (syntax/runtime)**: any other execution error in the final SQL. "
  "5. **SQL generation (clarified fact not used)**: the user stated a fact in the reference SQL, and the final SQL lacks it. "
  "6. **ambiguity resolution**: the encoder marked fewer than all critical ambiguities as addressed; split into never asked vs asked but still unresolved. "
  "7. **SQL generation (all resolved, wrong result)**: everything else.\n")
P("Secondary flags (not exclusive): forced submit (budget exhausted before a voluntary submit), "
  "≥1 schema-grounding error during the episode, ≥1 attempt of the disabled ask.\n")
TAX = {}
for (m, i), (cat, sql) in DIAG.items():
    if cat == "success": continue
    rec = float(S[(m, i)]["amb_recall"] or 0)
    if cat == "no_submission": c = "budget exhaustion"
    elif cat == "blocked_by_pool_gate": c = "tool usage"
    elif cat == "sql_error_schema_grounding": c = "schema grounding"
    elif cat == "sql_error_syntax_other": c = "SQL generation (syntax/runtime)"
    elif LOST.get((m, i)): c = "SQL generation (clarified fact not used)"
    elif rec < 1: c = "ambiguity resolution (never asked)" if NQA.get((m, i), 0) == 0 else "ambiguity resolution (asked, still unresolved)"
    else: c = "SQL generation (all resolved, wrong result)"
    TAX[(m, i)] = c
tcats = ["budget exhaustion", "tool usage", "schema grounding", "SQL generation (syntax/runtime)",
         "SQL generation (clarified fact not used)", "ambiguity resolution (never asked)", "ambiguity resolution (asked, still unresolved)",
         "SQL generation (all resolved, wrong result)"]
for sname in SUBSETS:
    sids = SUBSETS[sname]
    P(f"\n**{sname}**\n"); P("| primary cause | " + " | ".join(methods) + " |"); P("|---|" + "---|" * len(methods))
    for c in tcats: P(f"| {c} | " + " | ".join(str(sum(TAX.get((m, i)) == c for i in sids)) for m in methods) + " |")
    P("| *flag: forced submit among failures* | " + " | ".join(str(sum(TAX.get((m, i)) is not None and int(f(m, i, "forced_submit")) for i in sids)) for m in methods) + " |")
    sg = lambda m, i: any((h.get("action") or "").startswith(("execute", "submit")) and re.search(r"no such (column|table)|ambiguous column", h.get("observation") or "") for h in TRACE[(m, i)]["interaction_history"])
    P("| *flag: ≥1 schema error in episode (failed runs)* | " + " | ".join(str(sum(TAX.get((m, i)) is not None and sg(m, i) for i in sids)) for m in methods) + " |")

# 9 evaluation artifacts
P("\n## 9. Potential evaluation artifacts (official scoring unchanged)\n")
same = [(m, i) for (m, i), (c, _) in DIAG.items() if c.startswith("same_rowset")]
P(f"- Failed runs whose final result equals the reference as a multiset (rounded to 2 dp), so the evaluator rejected them on order or formatting: {len(same)}: "
  + (", ".join(f"{i}[{m}]" for m, i in sorted(same, key=lambda x: x[1])) or "none"))
for flag in ("gt_fails_own_evaluator", "known_defect", "time_dependent_gt", "single_row_result"):
    fi = [i for i in ids if flag in CAT[i]["evaluation_flags"]]
    P(f"- {flag} ({len(fi)}): " + ", ".join(f"{i}(" + "/".join("✓" if int(f(m, i, "success")) else "✗" for m in methods) + ")" for i in fi))
P(f"- order_sensitive tasks: {sum('order_sensitive' in CAT[i]['evaluation_flags'] for i in ids)}/{len(ids)}. "
  "Tie order on these can flip the result: see the multiset matches above.")
P("\nSensitivity: accuracy excluding gt_fails_own_evaluator, known_defect and time_dependent_gt tasks:\n")
clean = [i for i in ids if not set(CAT[i]["evaluation_flags"]) & {"gt_fails_own_evaluator", "known_defect", "time_dependent_gt"}]
P("| subset | n | " + " | ".join(methods) + " |"); P("|---|---|" + "---|" * len(methods))
P(f"| clean | {len(clean)} | " + " | ".join(f"{sum(int(f(m,i,'success')) for i in clean)/len(clean):.3f}" for m in methods) + " |")
with open(f"{exp}/failure_taxonomy.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["method", "instance_id", "pilot10", "diagnosis", "primary_cause", "lost_clarified_fact"]
                                  + [d for d, _ in DIMS])
    for (m, i), (c, _) in sorted(DIAG.items()):
        w.writerow([m, i, int(i in PILOT), c, TAX.get((m, i), "success"), int(LOST.get((m, i), False))] + [CAT[i][d] for d, _ in DIMS])

with open(f"{exp}/final_sql_diagnosis.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["method", "instance_id", "pilot10", "diagnosis"])
    for (m, i), (c, _) in sorted(DIAG.items()): w.writerow([m, i, int(i in PILOT), c])
print("\n".join(out))
