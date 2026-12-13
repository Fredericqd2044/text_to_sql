"""Static leak check: build the real turn-0 agent prompt (both methods) for every dev+test record and
verify no ground-truth SQL text reaches it (full SQL, or any 40-char window of whitespace-normalized SQL,
or the field name 'sol_sql'). Prints only counts."""
import json, os, re, sys, logging
logging.disable(logging.CRITICAL)
ROOT = os.path.expanduser("~/nlp-planpool")
sys.path.insert(0, f"{ROOT}/BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent")
from batch_run_bird_interact.sample_status import SampleStatus
from batch_run_bird_interact.prompt_utils import build_initial_agent_prompt
norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
leaks, n = [], 0
for split in ("dev", "test"):
    for i, l in enumerate(open(f"{ROOT}/data/mini-interact/mini_interact_{split}.jsonl")):
        r = json.loads(l)
        for m in ("baseline", "planpool", "planpool_v1"):
            st = SampleStatus(idx=i, original_data=r)
            p = norm(build_initial_agent_prompt(st, {"total_budget": 20.0, "remaining_budget": 20.0}, "bird_interact_sql", m)); n += 1
            for sql in r["sol_sql"]:
                g = norm(sql)
                wins = {g[k:k + 40] for k in range(0, max(1, len(g) - 40), 20)}
                if g in p or "sol_sql" in p or any(w in p for w in wins):
                    leaks.append((split, r["instance_id"], m))
print(f"prompts checked: {n}  leaks: {len(leaks)}", leaks[:5])
