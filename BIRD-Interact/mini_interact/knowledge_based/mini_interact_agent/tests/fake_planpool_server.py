"""Fake OpenAI-compatible server for the PLANPOOL integration test.
Scripts agent turns per sample (keyed by the user's question) and logs which pool
questions reach the user simulator. Usage: python fake_planpool_server.py <log> <port> <polar_ref_sql_file>"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

LOG, PORT, REF = sys.argv[1], int(sys.argv[2]), open(sys.argv[3]).read().strip()
MARKERS = ["P-rank1", "P-rank2", "P-rank3", "P-added", "C-only"]


def act(obj, a):
    return f"<thought>t</thought>\n<interaction_object>{obj}</interaction_object>\n<action>{a}</action>"


SCRIPTS = {
    "polar": [
        act("Environment", "get_schema()"),
        act("User", "ask('What is the sustainability rating?')"),                       # masked
        act("User", 'submit("SELECT 1")'),                                              # gated: no pool
        act("Environment", 'pool_generate([{"question": "P-rank2 which efficiency?", "phrase": "efficiency level", "rank": 2}, '
                           '{"question": "P-rank1 which rating formula?", "phrase": "sustainability rating", "rank": 1}, '
                           '{"question": "P-rank3 unneeded?", "phrase": "x", "rank": 3}])'),
        act("Environment", "pool_view()"),
        act("User", "pool_next()"),                                                     # P-rank1
        act("Environment", 'pool_drop(2, "not needed after answer")'),                  # drop P-rank3
        act("Environment", 'pool_add({"question": "P-added new need?", "phrase": "y", "rank": 1})'),
        act("User", 'submit("SELECT 1")'),                                              # gated: pending
        act("User", "pool_next()"),                                                     # P-added
        act("User", "pool_next()"),                                                     # P-rank2
        act("User", "pool_next()"),                                                     # nothing pending
        act("User", f'submit("""{REF}""")'),                                            # evaluated -> success
    ],
    "credit": [
        act("Environment", 'pool_generate([{"question": "C-only investments?", "phrase": "investments", "rank": 1}])'),
        act("User", "pool_next()"),
        act("User", 'submit("SELECT 1")'),                                              # evaluated -> fail, retry
    ],
}
turn = {"polar": 0, "credit": 0}


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        prompt = body["messages"][0]["content"]
        if body["model"].startswith("qwen"):
            q = prompt.split("User's Question:")[-1][:300]
            key = "polar" if "power device" in q else "credit"
            script = SCRIPTS[key]
            text = script[min(turn[key], len(script) - 1)]; turn[key] += 1
            rec = {"role": "agent", "sample": key, "turn": turn[key]}
        else:
            found = [m for m in MARKERS if m in prompt]
            is_enc = "unanswerable()" in prompt and "[[" not in prompt and "Your answer to AI" not in prompt
            text = "<s>labeled</s>" if is_enc else f"<s>ANS to {found}</s>"
            rec = {"role": "user_sim", "markers": found}
        with open(LOG, "a") as f:
            f.write(json.dumps(rec) + "\n")
        out = {"id": "x", "object": "chat.completion", "created": 0, "model": body["model"],
               "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": text}}],
               "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}}
        data = json.dumps(out).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)

    def log_message(self, *a):
        pass


HTTPServer(("127.0.0.1", PORT), H).serve_forever()
