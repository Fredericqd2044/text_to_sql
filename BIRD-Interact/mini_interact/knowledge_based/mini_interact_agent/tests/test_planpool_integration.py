"""Integration test: real main.py loop + DB + evaluator, fake LLM server (no API cost).
Runs polar_7 and credit_3 together with --method planpool; also checks baseline compatibility.
Run: python tests/test_planpool_integration.py <selfgt5.jsonl>"""
import json, os, subprocess, sys, tempfile, time

AGENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
DATA = sys.argv[1]
TMP = tempfile.mkdtemp()
recs = [json.loads(l) for l in open(DATA)]
idx = {r["instance_id"]: i for i, r in enumerate(recs)}
assert idx["polar_7"] + 1 == idx["credit_3"], "test expects polar_7 then credit_3"
ref_file = f"{TMP}/polar_ref.sql"; open(ref_file, "w").write(recs[idx["polar_7"]]["sol_sql"][0])


def run(method, port, server_args, max_turns, start, limit):
    log = f"{TMP}/{method}_server.log"
    srv = subprocess.Popen([PY, "-I", *server_args(log, port)])
    time.sleep(1.0)
    out = f"{TMP}/{method}/results.jsonl"
    env = dict(os.environ, PYTHONPATH=AGENT, OPENROUTER_BASE_URL=f"http://127.0.0.1:{port}/v1", OPENROUTER_API_KEY="dummy")
    try:
        subprocess.run([PY, "batch_run_bird_interact/main.py", "--data_path", DATA, "--output_path", out, "--mini_interact",
                        "--start_index", str(start), "--limit", str(limit), "--method", method,
                        "--agent_model", "openrouter/qwen/qwen3.5-9b", "--user_model", "openrouter/openai/gpt-6-luna",
                        "--user_patience_budget", "6", "--max_turns", str(max_turns), "--num_threads", "2",
                        "--log_file", f"{TMP}/{method}/exp.log"], cwd=AGENT, env=env, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        srv.kill()
    rows = {json.loads(l)["original_data"]["instance_id"]: json.loads(l) for l in open(out)}
    return rows, [json.loads(l) for l in open(log)], out


checks = []
def check(name, cond, detail=""):
    checks.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if not cond and detail else ""))


# ---------------- PLANPOOL run
pp_server = lambda log, port: [f"{AGENT}/tests/fake_planpool_server.py", log, str(port), ref_file]
rows, slog, out = run("planpool", 18781, pp_server, 13, idx["polar_7"], 2)
P, C = rows["polar_7"], rows["credit_3"]
H = P["interaction_history"]
obs = [t["observation"] for t in H]
act = [t["action"].split("(")[0] for t in H]

check("polar: masked ask rejected", obs[1].startswith("Error: ask(...) is disabled"))
check("polar: submit before pool rejected", "Generate the clarification pool first" in obs[2])
check("polar: pool generated with 3 items, ids 0-2", P["pool"]["next_id"] == 4 and [i["id"] for i in P["pool"]["items"]] == [0, 1, 2, 3])
check("polar: pool_view shows pool", "Clarification pool: 3 pending" in obs[4], obs[4][:120])
check("polar: 1st pool_next asks rank-1 item", "P-rank1" in obs[5] and "User's Response" in obs[5], obs[5][:200])
check("polar: drop applied", P["pool"]["items"][2]["status"] == "dropped" and "Dropped item #2" in obs[6])
check("polar: add applied", "Added item #3" in obs[7])
check("polar: submit with pending items rejected", "submission rejected" in obs[8] and "#3" in obs[8] and "#0" in obs[8], obs[8][:200])
check("polar: 2nd pool_next asks added rank-1 item", "P-added" in obs[9], obs[9][:150])
check("polar: 3rd pool_next asks rank-2 item", "P-rank2" in obs[10], obs[10][:150])
check("polar: pool_next on empty pool rejected", obs[11].startswith("Error: no pending pool items"))
check("polar: final gated-open submit evaluated as correct", P["phase1_completed"] and P["task_finished"] and P["last_reward"] == 1, obs[-1][:150])
check("polar: answers stored in pool", all(i["status"] == "answered" and i["answer"] for i in P["pool"]["items"] if i["id"] in (0, 1, 3)))

# simulator routing: questions reach the simulator in pool order, P-rank3 never asked, no cross-sample leakage
sim = [r["markers"] for r in slog if r["role"] == "user_sim"]
polar_q = [m[0] for m in sim if m and m[0].startswith("P-")]
check("routing: polar questions sent in order rank1, added, rank2 (encoder+decoder each)",
      polar_q == ["P-rank1", "P-rank1", "P-added", "P-added", "P-rank2", "P-rank2"], polar_q)
check("routing: dropped item never sent to simulator", all("P-rank3" not in m for m in sim))
check("routing: no simulator prompt mixes samples", all(not (any(x.startswith("P-") for x in m) and "C-only" in m) for m in sim))

# budget accounting: get_schema 1, masked ask .2, gated submit .2, generate/view 0, next 2, drop/add 0,
# gated submit .2, next 2, next 2, empty next .2, submit 3  => 10.8
spent = P["total_budget"] - P["remaining_budget"]
check("budget: polar spent 10.8 units", abs(spent - 10.8) < 1e-9, f"spent={spent}")
check("budget: per-turn trace matches", [round(H[i]["budget_after_action"]["remaining_budget"] - H[i + 1]["budget_after_action"]["remaining_budget"], 1)
      for i in range(len(H) - 1)] == [0.2, 0.2, 0.0, 0.0, 2.0, 0.0, 0.0, 0.2, 2.0, 2.0, 0.2, 3.0])

# isolation: credit_3 has its own pool and its own question only
check("isolation: credit pool has only its own item", [i["question"] for i in C["pool"]["items"]] == ["C-only investments?"])
check("isolation: credit item answered by simulator", C["pool"]["items"][0]["status"] == "answered")
check("isolation: credit submit evaluated (wrong SQL -> not finished by success)", not C["phase1_completed"])

# ---------------- Baseline compatibility
sys.path.insert(0, AGENT)
from batch_run_bird_interact.prompt_utils import build_initial_agent_prompt
from batch_run_bird_interact.sample_status import SampleStatus
s = SampleStatus(idx=0, original_data=recs[0])
cur = build_initial_agent_prompt(s, {"total_budget": 18.0, "remaining_budget": 18.0}, "mini_interact")
# Build the same prompt from the checkpointed baseline code in a temporary git worktree.
wt = f"{TMP}/wt_baseline"
subprocess.run(["git", "worktree", "add", "-q", wt, "baseline-working-v1"], cwd=AGENT, check=True)
try:
    dump = ("import json,sys;sys.path.insert(0,sys.argv[1]);"
            "from batch_run_bird_interact.prompt_utils import build_initial_agent_prompt as b;"
            "from batch_run_bird_interact.sample_status import SampleStatus as S;"
            "sys.stdout.write(b(S(idx=0,original_data=json.loads(open(sys.argv[2]).readline())),"
            "{'total_budget':18.0,'remaining_budget':18.0},'mini_interact'))")
    old_prompt = subprocess.run([PY, "-I", "-c", dump, f"{wt}/mini_interact/knowledge_based/mini_interact_agent", DATA],
                                capture_output=True, text=True).stdout
finally:
    subprocess.run(["git", "worktree", "remove", "--force", wt], cwd=AGENT)
check("baseline: default prompt identical to checkpoint baseline-working-v1", old_prompt and cur == old_prompt)
pp_prompt = build_initial_agent_prompt(SampleStatus(idx=0, original_data=recs[0]), {"total_budget": 18.0, "remaining_budget": 18.0}, "mini_interact", "planpool")
check("planpool prompt = baseline prompt + Figure 12 note", "Follow a POOL-ASK strategy" in pp_prompt and "POOL-ASK" not in cur)

# baseline run on the same fake script: pool actions are NOT interpreted, ask is NOT masked
rowsb, slogb, _ = run("baseline", 18782, pp_server, 4, idx["polar_7"], 1)
Hb = rowsb["polar_7"]["interaction_history"]
check("baseline: ask() goes to simulator (not masked)", "Error" not in Hb[1]["observation"] and rowsb["polar_7"]["pool"] is None, Hb[1]["observation"][:120])
check("baseline: submit not gated (evaluated)", "Submitted SQL failed test case" in Hb[2]["observation"], Hb[2]["observation"][:120])
check("baseline: pool_generate is an unknown action", "Unknown" in Hb[3]["observation"], Hb[3]["observation"][:120])

n_fail = sum(1 for _, ok in checks if not ok)
print(f"\n{len(checks) - n_fail}/{len(checks)} integration checks passed")
sys.exit(1 if n_fail else 0)
