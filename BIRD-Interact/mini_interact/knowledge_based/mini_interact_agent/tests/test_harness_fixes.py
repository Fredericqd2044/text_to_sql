"""Integration test for --harness_fixes: real main.py loop + DB + evaluator, fake LLM server (no API cost).
Run: python tests/test_harness_fixes.py <selfgt5.jsonl>   (uses polar_7, baseline method)"""
import json, os, subprocess, sys, tempfile, time

AGENT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
DATA = sys.argv[1]
TMP = tempfile.mkdtemp()
recs = [json.loads(l) for l in open(DATA)]
IDX = next(i for i, r in enumerate(recs) if r["instance_id"] == "polar_7")

SERVER = r'''
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
LOG, PORT = sys.argv[1], int(sys.argv[2])
def act(obj, a): return f"<thought>t</thought>\n<interaction_object>{obj}</interaction_object>\n<action>{a}</action>"
SCRIPT = [act("Environment", 'execute("SELECT 1")'),
          act("User", 'submit("SELECT nope FROM nothing_here")'),   # F3 bounce: error
          act("User", 'submit("SELECT 1 WHERE 0")'),                 # F3 bounce: empty
          ] + [act("User", "ask('Which rows count?')")] * 30 + [act("Environment", 'execute("SELECT 2")')]
n = [0]
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        p = body["messages"][0]["content"]
        if body["model"].startswith("qwen"):
            text = SCRIPT[min(n[0], len(SCRIPT) - 1)]; n[0] += 1
            rec = {"role": "agent", "schema": "[DATABASE SCHEMA" in p, "low": "LOW BUDGET" in p}
        else:
            is_enc = "unanswerable()" in p and "[[" not in p and "Your answer to AI" not in p
            text = "<s>labeled</s>" if is_enc else "<s>Only active ones.</s>"; rec = {"role": "user"}
        open(LOG, "a").write(json.dumps(rec) + "\n")
        out = {"id": "x", "object": "chat.completion", "created": 0, "model": body["model"],
               "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": text}}],
               "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}
        d = json.dumps(out).encode(); self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(d))); self.end_headers(); self.wfile.write(d)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", PORT), H).serve_forever()
'''
srv_file = f"{TMP}/srv.py"; open(srv_file, "w").write(SERVER)


def run(tag, port, extra):
    log = f"{TMP}/{tag}.log"
    srv = subprocess.Popen([PY, "-I", srv_file, log, str(port)]); time.sleep(1.0)
    out = f"{TMP}/{tag}/results.jsonl"
    env = dict(os.environ, PYTHONPATH=AGENT, OPENROUTER_BASE_URL=f"http://127.0.0.1:{port}/v1", OPENROUTER_API_KEY="dummy")
    try:
        subprocess.run([PY, "batch_run_bird_interact/main.py", "--data_path", DATA, "--output_path", out, "--mini_interact",
                        "--start_index", str(IDX), "--limit", "1", "--method", "baseline", *extra,
                        "--agent_model", "openrouter/qwen/qwen3.5-9b", "--user_model", "openrouter/openai/gpt-6-luna",
                        "--user_patience_budget", "6", "--max_turns", "40", "--num_threads", "1",
                        "--log_file", f"{TMP}/{tag}/exp.log"], cwd=AGENT, env=env, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        srv.kill()
    return json.loads(open(out).readline()), [json.loads(l) for l in open(log)]


checks = []
def check(name, cond, detail=""):
    checks.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + (f"  [{detail}]" if not cond else ""))

r, log = run("fix", 8771, ["--harness_fixes"])
H = r["interaction_history"]; ev = r["harness_events"]
agent = [x for x in log if x["role"] == "agent"]
check("F1 schema in every agent prompt", agent and all(x["schema"] for x in agent))
check("F2 checklist in initial prompt", "Submission checklist" in r["current_prompt"])
check("F3 broken submit bounced, not evaluated", H[1]["observation"].startswith("Error: submission rejected (pre-submit check): your SQL failed"), H[1]["observation"][:120])
check("F3 empty submit bounced once", H[2]["observation"].startswith("Error: submission rejected (pre-submit check): your SQL returned 0 rows"))
check("F3 bounce charged 0.2 only", abs((H[0]["budget_after_action"]["remaining_budget"] - H[2]["budget_after_action"]["remaining_budget"]) - 0.4) < 1e-6,
      [h["budget_after_action"]["remaining_budget"] for h in H[:3]])
check("F5 low-budget warning shown once", any(x["low"] for x in agent) and sum("LOW BUDGET" in h["observation"] for h in H) == 1, ev)
check("F5 recap lists clarification answers", any("Clarifications the user gave" in h["observation"] for h in H))
check("F4 forced non-submit replaced by last good SQL", any("forced_no_submit->last_ok_sql" in e for e in ev), ev)
check("F4 final action is an evaluated submit of SELECT 1", H[-1]["action"] == "submit('SELECT 1')" and r["task_finished"], H[-1]["action"])

r0, log0 = run("nofix", 8772, [])
check("flag off: no schema / checklist in prompt", not any(x["schema"] for x in log0 if x["role"] == "agent") and "Submission checklist" not in r0["current_prompt"])
check("flag off: broken submit evaluated as before", not r0["interaction_history"][1]["observation"].startswith("Error: submission rejected"))
check("flag off: no harness events", r0["harness_events"] == [])
print(f"\n{sum(checks)}/{len(checks)} passed")
sys.exit(0 if all(checks) else 1)
