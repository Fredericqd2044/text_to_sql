"""Spending guard for one run_batch.sh experiment.
spent = max(OpenRouter key usage delta since start, local list-price estimate from raw trace token counts).
Also stops on API failure: the first final (post-retry) failed call ("max retries reached" / "FATAL ERROR in
worker") or any HTTP 402 (credits) in either method's experiment.log -> API_ERROR_STOPPED marker (exit 3),
because main.py injects failed calls into the trace as agent actions / user answers.
When spent >= STOP, every process whose command line contains the experiment dir is killed (SIGTERM, then
SIGKILL), a BUDGET_STOPPED marker is written, and the guard exits. main.py saves progress every turn, so
traces up to the stop are kept. The key is read from the environment and never printed.
Usage: python budget_guard.py <exp_dir> <stop_usd> [poll_s]"""
import glob, json, os, signal, subprocess, sys, time, urllib.request
exp, STOP = sys.argv[1], float(sys.argv[2]); POLL = float(sys.argv[3]) if len(sys.argv) > 3 else 5
PRICE = {"agent": (0.083, 0.122), "user_sim": (0.10, 0.50)}
KEY = os.environ["OPENROUTER_API_KEY"]; BASE = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
def key_usage():
    try:
        req = urllib.request.Request("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {KEY}"})
        return float(json.load(urllib.request.urlopen(req, timeout=10))["data"]["usage"])
    except Exception:
        return None
def local_est():
    c = 0.0
    for f in glob.glob(f"{exp}/*/results.jsonl.*_raw_turn_*.jsonl"):
        role = "agent" if ".agent_raw_" in f else "user_sim"
        try:
            for l in open(f):
                u = json.loads(l).get("token_usage") or {}
                c += (u.get("prompt_tokens") or 0) / 1e6 * PRICE[role][0] + (u.get("completion_tokens") or 0) / 1e6 * PRICE[role][1]
        except Exception:
            pass
    return c
API_FATAL = ("Non-retryable error or max retries reached", "FATAL ERROR in worker", "Error code: 402")
def api_failure():
    for f in glob.glob(f"{exp}/*/experiment.log"):
        try:
            for line in open(f, errors="replace"):
                if any(k in line for k in API_FATAL): return f"{os.path.basename(os.path.dirname(f))}: {line.strip()[:200]}"
        except Exception:
            pass
    return None
def stop_all():
    for p in procs():
        try: os.kill(p, signal.SIGTERM)
        except ProcessLookupError: pass
    time.sleep(3)
    for p in procs():
        try: os.kill(p, signal.SIGKILL)
        except ProcessLookupError: pass
def procs():
    out = subprocess.run(["pgrep", "-f", f"main.py.*{exp}/"], capture_output=True, text=True).stdout.split()
    return [int(p) for p in out if int(p) != os.getpid()]
u0 = key_usage(); started = time.time()
while not os.path.isdir(exp):          # run_batch.sh creates the dir; nothing is spent before that
    time.sleep(0.5)
    if time.time() - started > 600: sys.exit("exp dir never appeared")
log = open(f"{exp}/budget_guard.log", "a")
print(f"start key_usage_baseline={'n/a' if u0 is None else round(u0, 6)} stop_at=${STOP} poll={POLL}s", file=log, flush=True)
while True:
    u = key_usage(); kd = (u - u0) if (u is not None and u0 is not None) else 0.0
    le = local_est(); spent = max(kd, le)
    print(f"t={time.time()-started:.0f}s key_delta=${kd:.4f} local_est=${le:.4f} spent=${spent:.4f}", file=log, flush=True)
    fail = api_failure()
    if fail:
        open(f"{exp}/API_ERROR_STOPPED", "w").write(f"{fail}\nspent=${spent:.4f} at t={time.time()-started:.0f}s\n")
        stop_all(); print("STOPPED (API failure): " + fail, file=log, flush=True); sys.exit(3)
    if spent >= STOP:
        open(f"{exp}/BUDGET_STOPPED", "w").write(f"spent=${spent:.4f} key_delta=${kd:.4f} local_est=${le:.4f} at t={time.time()-started:.0f}s\n")
        stop_all(); print("STOPPED", file=log, flush=True); sys.exit(2)
    if os.path.exists(f"{exp}/config.txt") and "finished=" in open(f"{exp}/config.txt").read():
        print("run finished", file=log, flush=True); sys.exit(0)
    time.sleep(POLL)
