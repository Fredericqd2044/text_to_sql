"""Build the SELF-ANNOTATED evaluation subset (not official BIRD ground truth).

Output: data/mini-interact/mini_interact_selfgt5.jsonl  (same folder as the DBs, as main.py requires)
Only `sol_sql`, `query` (clear question, from LiveSQLBench) and provenance fields are added;
all public Mini-Interact fields are kept unchanged. The agent prompt only ever uses
`amb_user_query`; `sol_sql`/`query` are read by the user simulator and the evaluator.
"""
import json, os

ROOT = os.path.expanduser("~/nlp-planpool")
ref = json.load(open(f"{ROOT}/selfgt/reference_sql.json"))
lsb = {json.loads(l)["instance_id"]: json.loads(l) for l in open(f"{ROOT}/data/livesqlbench-sqlite/livesqlbench_data_sqlite.jsonl")}
out_path = f"{ROOT}/data/mini-interact/mini_interact_selfgt5.jsonl"

n = 0
with open(out_path, "w") as out:
    for line in open(f"{ROOT}/data/mini-interact/mini_interact.jsonl"):
        rec = json.loads(line)
        item = ref.get(rec["instance_id"])
        if not item or item.get("status") != "validated":
            continue
        rec["sol_sql"] = [item["sql"]]
        rec["query"] = lsb[rec["instance_id"]]["query"]
        rec["gt_source"] = "SELF_ANNOTATED_NOT_OFFICIAL"
        rec["gt_note"] = "Reconstructed by course project from annotation snippets + KB + LiveSQLBench clear query; see selfgt/reference_sql.json"
        out.write(json.dumps(rec, ensure_ascii=False) + "\n"); n += 1
print(f"wrote {n} records -> {out_path}")
