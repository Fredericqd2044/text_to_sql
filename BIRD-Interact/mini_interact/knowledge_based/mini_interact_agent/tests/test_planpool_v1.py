"""Tests for PLANPOOL-V1 (prompt-compliance variant). No API cost: no LLM is called except a local fake server.
Run: python tests/test_planpool_v1.py <dev.jsonl> <selfgt5.jsonl>
  1. reproducibility: baseline and planpool initial prompts are byte-identical to the frozen tag planpool-impl-v1
     (all dev records)
  2. V1 prompt: no ask()/ask-tips anywhere, documents all pool tools, keeps the shared parts of the base prompt,
     ends with the user's question + budget note, contains no GT SQL
  3. V1 demo: every pool observation in the demo is exactly what planpool.py produces
  4. semantics: identical scripted fake-agent runs with --method planpool and --method planpool_v1 produce
     identical interaction histories (actions, observations, rewards, budgets) and pool states
"""
import json, os, re, subprocess, sys, tempfile, time

AGENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AGENT)
import logging; logging.disable(logging.CRITICAL)
from batch_run_bird_interact.sample_status import SampleStatus
from batch_run_bird_interact.prompt_utils import build_initial_agent_prompt
from batch_run_bird_interact import planpool as P
from batch_run_bird_interact import planpool_v1 as V1
from experiments.utils.prompts import TemplateReActUserBirdInteract

PY = sys.executable
DEV, SELFGT5 = sys.argv[1], sys.argv[2]
TMP = tempfile.mkdtemp()
dev = [json.loads(l) for l in open(DEV)]
checks = []
def check(name, cond, detail=""):
    checks.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if not cond and detail else ""))

BUDGET = {"total_budget": 20.0, "remaining_budget": 20.0}
def prompt(rec, method, i=0):
    return build_initial_agent_prompt(SampleStatus(idx=i, original_data=rec), BUDGET, "bird_interact_sql", method)

# ---------------------------------------------------------------- 1. reproducibility vs frozen tag
wt = f"{TMP}/wt"
subprocess.run(["git", "worktree", "add", "-q", "--detach", wt, "planpool-impl-v1"], cwd=AGENT, check=True)
try:
    wt_agent = os.path.join(wt, os.path.relpath(AGENT, subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=AGENT,
                                                                      capture_output=True, text=True).stdout.strip()))
    dump = f"{TMP}/frozen_prompts.json"
    code = ("import json,sys,logging; logging.disable(logging.CRITICAL)\n"
            "from batch_run_bird_interact.sample_status import SampleStatus\n"
            "from batch_run_bird_interact.prompt_utils import build_initial_agent_prompt\n"
            "B={'total_budget':20.0,'remaining_budget':20.0}; out={}\n"
            f"for i,l in enumerate(open({DEV!r})):\n"
            "    r=json.loads(l)\n"
            "    for m in ('baseline','planpool'): out[r['instance_id']+'|'+m]=build_initial_agent_prompt(SampleStatus(idx=0,original_data=r),B,'bird_interact_sql',m)\n"
            f"json.dump(out,open({dump!r},'w'))\n")
    subprocess.run([PY, "-c", code], cwd=wt_agent, env=dict(os.environ, PYTHONPATH=wt_agent), check=True,
                   stderr=subprocess.DEVNULL)
    frozen = json.load(open(dump))
finally:
    subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=AGENT)
for m in ("baseline", "planpool"):
    same = all(prompt(r, m) == frozen[r["instance_id"] + "|" + m] for r in dev)
    check(f"{m}: initial prompt byte-identical to planpool-impl-v1 for all {len(dev)} dev records", same)

# ---------------------------------------------------------------- 2. V1 prompt content
tmpl = TemplateReActUserBirdInteract("SQLITE", "BIRD-Interact")
base_sys, v1_sys = tmpl.get_init_msg(), V1.build_v1_system_prompt(tmpl)
norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
ok_noask, ok_tools, ok_tail, ok_leak = True, True, True, True
for r in dev:
    p = prompt(r, "planpool_v1")
    ok_noask &= ("ask(" not in p) and ("ASKING CLARIFYING QUESTIONS" not in p) and ("ONE QUESTION AT A TIME" not in p)
    ok_tools &= all(f"{t}(" in p for t in ("pool_generate", "pool_next", "pool_add", "pool_drop", "pool_view", "submit", "execute"))
    ok_tail &= p.rstrip().endswith("If the budget runs out, you must submit.]") and p.count(r["amb_user_query"]) == 1
    g = norm(r["sol_sql"][0]); pn = norm(p)
    ok_leak &= not any(g[k:k + 40] in pn for k in range(0, max(1, len(g) - 40), 20))
check("V1: no ask()/ask-strategy text in any initial prompt (dev)", ok_noask)
check("V1: documents pool_generate/next/add/drop/view + submit/execute", ok_tools)
check("V1: user question appears once, budget note last", ok_tail)
check("V1: no GT SQL (40-char window) in any initial prompt (dev)", ok_leak)
check("baseline prompt still documents ask() (unchanged)", "`ask(question)`" in prompt(dev[0], "baseline"))
check("reproduction planpool prompt still = base + Figure 12 (unchanged)", P.PLANPOOL_SYSTEM_NOTE in prompt(dev[0], "planpool")
      and "`ask(question)`" in prompt(dev[0], "planpool"))
# shared parts kept: interaction format, all environment actions, patience note
shared = [base_sys[base_sys.index("## Interaction Format"):base_sys.index("- interaction_object: `User`")],
          base_sys[base_sys.index("After each action, you'll see"):base_sys.index("# Important Strategy Tips")]]
check("V1: interaction format + environment action block + patience note identical to base", all(s in v1_sys for s in shared))
check("V1: submit action description kept (+ gate note)", "`submit(sql)`" in v1_sys and "accepted only after pool_generate" in v1_sys)

# ---------------------------------------------------------------- 3. demo observations = real tool output
class _S: pool = None; pool_question_id = None
s = _S(); obs = []
gen = re.search(r"<action>\n(pool_generate\(.*?\))\n</action>", V1.V1_DEMO, re.S).group(1)
obs.append(P.handle_local_action(s, gen))
answers = re.findall(r"User's Response: (.*)\n", V1.V1_DEMO)
def nxt(a): it = P.pop_next(s); obs.append(P.record_answer(s, it["id"], a))
nxt(answers[0])
add = re.search(r"<action>\n(pool_add\(.*?\))\n</action>", V1.V1_DEMO, re.S).group(1)
obs.append(P.handle_local_action(s, add))
for a in answers[1:4]: nxt(a)
check("V1 demo: all 6 pool observations match planpool.py output exactly",
      all(("Observation: " + o) in V1.V1_DEMO for o in obs), [o[:60] for o in obs if ("Observation: " + o) not in V1.V1_DEMO])
check("V1 demo: every step has thought/object/action", V1.V1_DEMO.count("<thought>") == V1.V1_DEMO.count("<action>") == 11)

# ---------------------------------------------------------------- 4. identical semantics under a scripted agent
recs = [json.loads(l) for l in open(SELFGT5)]
idx = {r["instance_id"]: i for i, r in enumerate(recs)}
ref = f"{TMP}/polar_ref.sql"; open(ref, "w").write(recs[idx["polar_7"]]["sol_sql"][0])
def run(method, port):
    log = f"{TMP}/{method}_server.log"
    srv = subprocess.Popen([PY, "-I", os.path.join(AGENT, "tests/fake_planpool_server.py"), log, str(port), ref])
    time.sleep(1.0)
    out = f"{TMP}/{method}/results.jsonl"
    env = dict(os.environ, PYTHONPATH=AGENT, OPENROUTER_BASE_URL=f"http://127.0.0.1:{port}/v1", OPENROUTER_API_KEY="dummy")
    try:
        subprocess.run([PY, "batch_run_bird_interact/main.py", "--data_path", SELFGT5, "--output_path", out, "--mini_interact",
                        "--start_index", str(idx["polar_7"]), "--limit", "2", "--method", method,
                        "--agent_model", "openrouter/qwen/qwen3.5-9b", "--user_model", "openrouter/openai/gpt-6-luna",
                        "--user_patience_budget", "6", "--max_turns", "30", "--num_threads", "2",
                        "--log_file", f"{TMP}/{method}/exp.log"], cwd=AGENT, env=env, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        srv.kill()
    rows = {json.loads(l)["original_data"]["instance_id"]: json.loads(l) for l in open(out)}
    return rows, out
a, _ = run("planpool", 18891)
b, out_b = run("planpool_v1", 18892)
keys = ("turn", "action", "observation", "reward", "budget_after_action")
same_hist = all([{k: t.get(k) for k in keys} for t in a[i]["interaction_history"]] ==
                [{k: t.get(k) for k in keys} for t in b[i]["interaction_history"]] for i in a)
check("planpool vs planpool_v1: identical histories (actions, observations, rewards, budgets)", same_hist)
check("planpool vs planpool_v1: identical final pools, outcomes, budgets",
      all(a[i]["pool"] == b[i]["pool"] and a[i]["phase1_completed"] == b[i]["phase1_completed"]
          and a[i]["remaining_budget"] == b[i]["remaining_budget"] for i in a))
check("scripted run exercised masked ask, gate rejection, pool_drop, pool_add, success",
      any("disabled" in (t["observation"] or "") for t in b["polar_7"]["interaction_history"])
      and any((t["observation"] or "").startswith("Error: submission rejected") for t in b["polar_7"]["interaction_history"])
      and b["polar_7"]["pool"]["items"][2]["status"] == "dropped" and b["polar_7"]["phase1_completed"])
p1 = json.loads(open(out_b + ".agent_raw_turn_1.jsonl").readline())["prompt"]
check("planpool_v1 run: the prompt actually sent to the model has no ask() and has the V1 note",
      "ask(" not in p1 and "pool_add({" in p1 and "Explore briefly first" in p1)

print(f"\n{sum(checks)}/{len(checks)} V1 checks passed")
sys.exit(0 if all(checks) else 1)
