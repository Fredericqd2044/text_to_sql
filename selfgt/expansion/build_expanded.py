"""Build the FROZEN expanded SELF-ANNOTATED subset (not official BIRD ground truth).

= the 5 frozen records of mini_interact_selfgt5.jsonl (copied byte-for-byte)
+ every task in tasks.py whose entry in expansion_validation.json is fully VALID
  and which is not listed in exclusions.json.
Output must live next to the DB folders (main.py requirement).
"""
import json, os, sys
ROOT = os.path.expanduser("~/nlp-planpool")
sys.path.insert(0, f"{ROOT}/selfgt/expansion")
from tasks import TASKS

val = json.load(open(f"{ROOT}/selfgt/expansion/expansion_validation.json"))
exc = json.load(open(f"{ROOT}/selfgt/expansion/exclusions.json"))
skip = set(exc["excluded"]) | set(exc["deferred"])
lsb = {json.loads(l)["instance_id"]: json.loads(l) for l in open(f"{ROOT}/data/livesqlbench-sqlite/livesqlbench_data_sqlite.jsonl")}
pub = {json.loads(l)["instance_id"]: json.loads(l) for l in open(f"{ROOT}/data/mini-interact/mini_interact.jsonl")}
old_lines = open(f"{ROOT}/data/mini-interact/mini_interact_selfgt5.jsonl").read().splitlines()
old_ids = [json.loads(l)["instance_id"] for l in old_lines]

new = [k for k in TASKS if k not in skip and val.get(k, {}).get("valid")]
assert not set(new) & set(old_ids)
n_total = len(old_lines) + len(new)
out_path = f"{ROOT}/data/mini-interact/mini_interact_selfgt{n_total}.jsonl"
with open(out_path, "w") as out:
    for l in old_lines:
        out.write(l + "\n")
    for k in new:
        rec = dict(pub[k])
        rec["sol_sql"] = [TASKS[k]["sql"]]
        rec["query"] = lsb[k]["query"]
        rec["gt_source"] = "SELF_ANNOTATED_NOT_OFFICIAL"
        rec["gt_note"] = ("Reconstructed by course project (expansion round) from annotation snippets + KB + "
                          "LiveSQLBench clear query; see selfgt/expansion/tasks.py and expansion_validation.json")
        rec["selfgt_confidence"] = TASKS[k]["confidence"]
        out.write(json.dumps(rec, ensure_ascii=False) + "\n")
print(f"wrote {n_total} records ({len(old_lines)} frozen + {len(new)} new) -> {out_path}")
for i, k in enumerate(old_ids + new): print(i, k)
