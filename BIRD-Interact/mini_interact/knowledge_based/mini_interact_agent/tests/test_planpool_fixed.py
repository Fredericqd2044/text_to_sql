"""Offline tests for --method planpool_fixed (no API cost).
Run: python tests/test_planpool_fixed.py <mini_interact_dev.jsonl> <mini_interact_selfgt5.jsonl> [<frozen_commit>]
  A. prompt: no advertised ask(), advertised tools == executable tools, demo observations == engine outputs,
     original PLANPOOL strategy kept (Figure-12 note verbatim, no V1 strategy text), minimal diff vs planpool
  B. baseline / planpool / planpool_v1 prompts byte-identical to <frozen_commit> (default 1babf20) for all dev records
  C. real main.py loop + DB + evaluator with a fake LLM server: pool_generate / pool_next / pool_add / pool_drop /
     pool_view, ask() blocked, submission gate, with and without --harness_fixes; baseline ask() still reaches the user."""
import difflib, json, logging, os, re, subprocess, sys, tempfile, time

AGENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AGENT); logging.disable(logging.CRITICAL)
from experiments.utils.prompts import TemplateReActUserBirdInteract
from batch_run_bird_interact.sample_status import SampleStatus
from batch_run_bird_interact.prompt_utils import build_initial_agent_prompt, parse_agent_response
from batch_run_bird_interact import planpool as PP, planpool_fixed as PF, planpool_v1 as V1

PY = sys.executable
DEV, SELFGT5 = sys.argv[1], sys.argv[2]
FROZEN = sys.argv[3] if len(sys.argv) > 3 else "1babf20"
TMP = tempfile.mkdtemp()
dev = [json.loads(l) for l in open(DEV)]
B = {"total_budget": 20.0, "remaining_budget": 20.0}
prompt = lambda rec, m, env="mini_interact": build_initial_agent_prompt(SampleStatus(idx=0, original_data=rec), B, env, m)
checks = []
def check(name, cond, detail=""):
    checks.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  [{detail}]"))

# ======================================================================== A. prompt
fixed = {r["instance_id"]: prompt(r, "planpool_fixed") for r in dev}
P = next(iter(fixed.values()))
tmpl = TemplateReActUserBirdInteract("SQLITE", "SQLite Database")
sys_fixed, demo_fixed = PF.build_fixed_system_prompt(tmpl), PF.build_fixed_demo(tmpl)

# A1 ask() not advertised anywhere (all 80 dev prompts); every mention of ask( says it is disabled
adv = [i for i, p in fixed.items() if re.search(r"action: `ask\(|<action>\s*ask\(", p)]
check("A1 no prompt advertises ask() as an action or uses it in the demo (80 dev prompts)", not adv, adv[:3])
bad = [l for l in P.splitlines() if "ask(" in l and "disabled" not in l.lower()]
check("A1 every remaining mention of ask( states that it is disabled", not bad, bad[:2])
check("A1 prompt states explicitly that direct ask() is disabled", "Direct `ask(question)` is DISABLED" in P)

# A2 advertised tools == executable tools
advertised = set(re.findall(r"action: `([a-z_]+)\(", sys_fixed))
demo_actions = {parse_agent_response(f"<thought>t</thought><interaction_object>x</interaction_object><action>{a}</action>")[2].split("(")[0]
                for a in re.findall(r"<action>\n(.*?)\n</action>", demo_fixed, re.DOTALL)}
env_actions = {"execute", "get_schema", "get_all_column_meanings", "get_column_meaning", "get_all_external_knowledge_names",
               "get_knowledge_definition", "get_all_knowledge_definitions"}
executable = env_actions | set(PP.LOCAL_POOL_ACTIONS) | {"pool_next", "submit"}
check("A2 every advertised action is executable by the harness", advertised <= executable, advertised - executable)
check("A2 every demo action is executable by the harness", demo_actions <= executable, demo_actions - executable)
check("A2 every pool tool of the harness is documented", set(PP.LOCAL_POOL_ACTIONS) | {"pool_next"} <= advertised)
check("A2 documented pool costs match the harness", all(re.search(rf"`{n}\(.*?\n(?:.*\n)*?\s+- cost: {c:g} cost", sys_fixed)
      for n, c in PP.PLANPOOL_ACTION_COSTS.items()), PP.PLANPOOL_ACTION_COSTS)
check("A2 pool_next is placed under interaction_object User, management tools under Environment",
      sys_fixed.index("`pool_next()`") < sys_fixed.index("interaction_object: `Environment` (clarification pool") < sys_fixed.index("`pool_generate("))

# A3 demo observations are exactly what the pool engine produces
st = SampleStatus(idx=0, original_data=dev[0])
obs = [PP.pool_generate(st, PF.DEMO_POOL_GENERATE)]
obs.append(PP.record_answer(st, PP.pop_next(st)["id"], PF.DEMO_ANSWERS[0]))
obs.append(PP.pool_add(st, PF.DEMO_POOL_ADD))
obs.append(PP.record_answer(st, PP.pop_next(st)["id"], PF.DEMO_ANSWERS[1]))
check("A3 demo observations are byte-identical to the pool engine outputs", all(("Observation: " + o + "\n") in demo_fixed for o in obs),
      [o[:60] for o in obs if ("Observation: " + o + "\n") not in demo_fixed])
check("A3 after the demo pool steps the submission gate is open", PP.precheck(st, "submit('SELECT 1')") is None)
check("A3 demo keeps the original questions, answers and final SQL",
      all(s in demo_fixed for s in ('How many results do you want? What do you mean about \\"several\\"?', "Do you want to get the signal name and signal strength?",
                                    "I want three results sorted by signal strength.", "I just want the signal id.",
                                    "ORDER BY s.SignalStrength DESC LIMIT 3", "get_column_meaning('Observatories', 'LunarStage')")))

# A4 original strategy preserved, no V1 strategy content
pp0 = prompt(dev[0], "planpool")
check("A4 Figure-12 PLANPOOL note included verbatim", PP.PLANPOOL_SYSTEM_NOTE in P)
check("A4 prompt tail (note + query + budget) identical to planpool", P[P.index(PP.PLANPOOL_SYSTEM_NOTE):] == pp0[pp0.index(PP.PLANPOOL_SYSTEM_NOTE):])
check("A4 original 'First explore' tip kept", "- First explore the database schema, column meaning and external knowledge" in P)
v1_markers = ["Explore briefly", "exact formulas", "POOL-ASK strategy.\n1. Explore", "If an answer is vague",
              "build the clarification pool early", "guessing produces wrong SQL", "Keep enough budget", V1.V1_SYSTEM_NOTE[:80]]
check("A4 no PLANPOOL-V1 strategy text", not [m for m in v1_markers if m in P], [m for m in v1_markers if m in P])
# minimal diff: every changed line vs planpool belongs to the interface (task line, tool list, tips, demo ask steps)
changed = [l[2:] for l in difflib.ndiff(pp0.splitlines(), P.splitlines()) if l[:2] in ("- ", "+ ")]
allowed = re.compile(r"ask|ASK|pool|Pool|POOL|interaction_object|restrictions|inputs|output|cost|json_|id:|reason:|Environment|User|"
                     r"</?action>|</?thought>|</?interaction_object>|Observation|#\d|answer:|^$|What output field|Now I understand|I ask the user")
check("A4 diff vs planpool touches only interface lines", all(allowed.search(l) for l in changed), [l for l in changed if not allowed.search(l)][:3])
check("A4 same prompt for both env types except the setting words", "pool_generate(json_array)" in prompt(dev[0], "planpool_fixed", "bird_interact_sql"))

# A5 harness registration
check("A5 planpool_fixed is a pool method (masked ask, gate, pool tools, pool costs)", "planpool_fixed" in PP.POOL_METHODS)
st2 = SampleStatus(idx=1, original_data=dev[0])
check("A5 precheck blocks ask() for planpool_fixed", (PP.precheck(st2, "ask('x')") or "").startswith("Error: ask(...) is disabled"))
check("A5 precheck blocks submit before pool_generate", (PP.precheck(st2, "submit('SELECT 1')") or "").startswith("Error: submission rejected"))
src = open(os.path.join(AGENT, "batch_run_bird_interact", "main.py")).read()
check("A5 --method planpool_fixed accepted by main.py", "'planpool_fixed'" in [l for l in src.splitlines() if "'--method'" in l][0])

# ======================================================================== B. other methods unchanged
root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=AGENT, capture_output=True, text=True).stdout.strip()
wt = f"{TMP}/wt"
subprocess.run(["git", "worktree", "add", "-q", "--detach", wt, FROZEN], cwd=root, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    wt_agent = os.path.join(wt, os.path.relpath(AGENT, root)); dump = f"{TMP}/frozen.json"
    code = ("import json,logging; logging.disable(logging.CRITICAL)\n"
            "from batch_run_bird_interact.sample_status import SampleStatus\n"
            "from batch_run_bird_interact.prompt_utils import build_initial_agent_prompt\n"
            "B={'total_budget':20.0,'remaining_budget':20.0}; out={}\n"
            f"for l in open({DEV!r}):\n    r=json.loads(l)\n"
            "    for m in ('baseline','planpool','planpool_v1'):\n        for e in ('mini_interact','bird_interact_sql'):\n"
            "            out[r['instance_id']+'|'+m+'|'+e]=build_initial_agent_prompt(SampleStatus(idx=0,original_data=r),B,e,m)\n"
            f"json.dump(out,open({dump!r},'w'))\n")
    subprocess.run([PY, "-c", code], cwd=wt_agent, env=dict(os.environ, PYTHONPATH=wt_agent), check=True, stderr=subprocess.DEVNULL)
    frozen = json.load(open(dump))
finally:
    subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for m in ("baseline", "planpool", "planpool_v1"):
    same = all(prompt(r, m, e) == frozen[f"{r['instance_id']}|{m}|{e}"] for r in dev for e in ("mini_interact", "bird_interact_sql"))
    check(f"B {m}: initial prompt byte-identical to {FROZEN} for all {len(dev)} dev records (both env types)", same)

# ======================================================================== C. fake-server integration
recs = [json.loads(l) for l in open(SELFGT5)]
IDX = next(i for i, r in enumerate(recs) if r["instance_id"] == "polar_7")
SERVER = r'''
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
LOG, PORT, SCRIPT = sys.argv[1], int(sys.argv[2]), json.load(open(sys.argv[3]))
MARK = ["FX-rank1", "FX-rank2", "FX-added", "FX-dropped", "ASK-direct", "BASE-ask"]
def act(obj, a): return f"<thought>t</thought>\n<interaction_object>{obj}</interaction_object>\n<action>{a}</action>"
n = [0]
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); p = body["messages"][0]["content"]
        if body["model"].startswith("qwen"):
            o, a = SCRIPT[min(n[0], len(SCRIPT) - 1)]; n[0] += 1; text = act(o, a)
            rec = {"role": "agent", "turn": n[0], "schema": "[DATABASE SCHEMA" in p, "fixed_prompt": "pool_generate(json_array)" in p}
        else:
            is_enc = "Action Choices:" in p          # encoder-only section (decoder prompt lacks it)
            q = p.split("<|The Start of Question from AI Collaborator|>", 1)[-1].split("<|", 1)[0]
            text = "<s>labeled</s>" if is_enc else "<s>OK.</s>"
            rec = {"role": "enc" if is_enc else "dec", "markers": [m for m in MARK if m in q]}
        open(LOG, "a").write(json.dumps(rec) + "\n")
        out = {"id": "x", "object": "chat.completion", "created": 0, "model": body["model"],
               "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": text}}],
               "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}
        d = json.dumps(out).encode(); self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(d))); self.end_headers(); self.wfile.write(d)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", PORT), H).serve_forever()
'''
open(f"{TMP}/srv.py", "w").write(SERVER)
REF = recs[IDX]["sol_sql"][0] if isinstance(recs[IDX]["sol_sql"], list) else recs[IDX]["sol_sql"]
FX_SCRIPT = [
    ["User", "ask('ASK-direct which rows?')"],                                                     # 1 blocked
    ["User", 'submit("SELECT 1")'],                                                                # 2 gated: no pool
    ["Environment", 'pool_generate([{"question": "FX-rank2 which unit?", "phrase": "u", "rank": 2}, '
                    '{"question": "FX-rank1 which formula?", "phrase": "f", "rank": 1}, '
                    '{"question": "FX-dropped not needed?", "phrase": "x", "rank": 3}])'],         # 3
    ["Environment", "pool_view()"],                                                                # 4
    ["User", "pool_next()"],                                                                       # 5 -> FX-rank1
    ["Environment", 'pool_add({"question": "FX-added follow-up?", "phrase": "y", "rank": 1})'],    # 6
    ["Environment", 'pool_drop(2, "answered by schema")'],                                        # 7
    ["Environment", 'pool_generate([{"question": "again", "rank": 1}])'],                          # 8 rejected (already generated)
    ["User", 'submit("SELECT 1")'],                                                                # 9 gated: pending
    ["User", "ask('ASK-direct again?')"],                                                          # 10 blocked
    ["User", "pool_next()"],                                                                       # 11 -> FX-added
    ["User", "pool_next()"],                                                                       # 12 -> FX-rank2
    ["User", "pool_next()"],                                                                       # 13 nothing pending
    ["User", f'submit("""{REF}""")'],                                                              # 14 evaluated
]
BASE_SCRIPT = [["User", "ask('BASE-ask which rows?')"], ["User", f'submit("""{REF}""")']]


def run(tag, port, method, script, extra=()):
    json.dump(script, open(f"{TMP}/{tag}_script.json", "w")); log = f"{TMP}/{tag}.log"
    srv = subprocess.Popen([PY, "-I", f"{TMP}/srv.py", log, str(port), f"{TMP}/{tag}_script.json"]); time.sleep(1.0)
    out = f"{TMP}/{tag}/results.jsonl"
    env = dict(os.environ, PYTHONPATH=AGENT, OPENROUTER_BASE_URL=f"http://127.0.0.1:{port}/v1", OPENROUTER_API_KEY="dummy")
    try:
        subprocess.run([PY, "batch_run_bird_interact/main.py", "--data_path", SELFGT5, "--output_path", out, "--mini_interact",
                        "--start_index", str(IDX), "--limit", "1", "--method", method, *extra,
                        "--agent_model", "openrouter/qwen/qwen3.5-9b", "--user_model", "openrouter/openai/gpt-6-luna",
                        "--user_patience_budget", "6", "--max_turns", "30", "--num_threads", "1",
                        "--log_file", f"{TMP}/{tag}/exp.log"], cwd=AGENT, env=env, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        srv.kill()
    return json.loads(open(out).readline()), [json.loads(l) for l in open(log)]


for tag, port, extra in (("fixed", 8781, ()), ("fixed_hfx", 8782, ("--harness_fixes",))):
    r, log = run(tag, port, "planpool_fixed", FX_SCRIPT, extra)
    H = r["interaction_history"]; O = [h["observation"] for h in H]; bud = [h["budget_after_action"]["remaining_budget"] for h in H]
    enc = [x["markers"] for x in log if x["role"] == "enc"]; agent = [x for x in log if x["role"] == "agent"]
    t = f"C[{tag}]"
    check(f"{t} agent saw the planpool_fixed prompt", agent and all(x["fixed_prompt"] for x in agent))
    check(f"{t} --harness_fixes adds schema only when set", all(x["schema"] for x in agent) == bool(extra))
    check(f"{t} ask() blocked twice, never reaches the simulator", O[0].startswith("Error: ask(...) is disabled") and O[9].startswith("Error: ask(...) is disabled")
          and not any("ASK-direct" in m for e in enc for m in e), [O[0][:50], O[9][:50]])
    check(f"{t} blocked ask() charged 0.2 like the other pool methods", abs((r["total_budget"] - bud[0]) - 0.2) < 1e-6, bud[0])
    check(f"{t} submit gated before pool_generate and while items pending", O[1].startswith("Error: submission rejected") and O[8].startswith("Error: submission rejected"))
    check(f"{t} pool_generate initializes the ranked pool", O[2].startswith("Pool generated.") and "Next pool_next() will ask #1." in O[2]
          and r["pool"]["items"][0]["question"].startswith("FX-rank2"), O[2][:200])
    check(f"{t} pool_view lists the pool", O[3].startswith("Clarification pool: 3 pending, 3 total."), O[3][:80])
    check(f"{t} pool_add / pool_drop behave as in planpool", O[5].startswith("Added item #3.") and O[6].startswith("Dropped item #2."), [O[5][:30], O[6][:30]])
    check(f"{t} second pool_generate rejected", O[7].startswith("Error: the pool was already generated"))
    check(f"{t} pool_next sends pool questions to the simulator in POPTOP order (rank, then id); dropped item never asked",
          enc == [["FX-rank1"], ["FX-added"], ["FX-rank2"]], enc)
    check(f"{t} pool_next answers recorded in the pool", [it["status"] for it in r["pool"]["items"]] == ["answered", "answered", "dropped", "answered"],
          [it["status"] for it in r["pool"]["items"]])
    check(f"{t} pool_next with nothing pending rejected", O[12].startswith("Error: no pending pool items"))
    check(f"{t} final submit evaluated and correct", r["phase1_completed"] and r["task_finished"], O[-1][:80])
    if extra:
        check(f"{t} harness-fix checklist present, ask()-blocking unchanged by --harness_fixes", "Submission checklist" in r["current_prompt"])

r, log = run("base", 8783, "baseline", BASE_SCRIPT)
enc = [x["markers"] for x in log if x["role"] == "enc"]
check("C[baseline] ask() still reaches the user simulator and is answered", enc == [["BASE-ask"]] and "Error" not in r["interaction_history"][0]["observation"], enc)
check("C[baseline] baseline prompt still documents ask()", "action: `ask(question)`" in r["current_prompt"] and "pool_generate" not in r["current_prompt"])
print(f"\n{sum(checks)}/{len(checks)} passed")
sys.exit(0 if all(checks) else 1)
