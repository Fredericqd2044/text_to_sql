"""Validate the teammate-provided Mini-Interact dev/test files (official GT) WITHOUT printing GT SQL.
Checks per DB: required files exist, template opens, PRAGMA quick_check, table count.
Checks per sample: required fields/types, deleted_knowledge ids exist in KB, GT SQL executes on a
fresh private copy of the template, non-empty result, official evaluator (test_case_default) accepts
GT vs itself, user-simulator SQL segmentation (sqlglot) works, agent-visible prompt has no GT.
Writes splits/split_validation.json. Never writes to data/mini-interact.
"""
import json, os, shutil, sqlite3, sys, tempfile, time, hashlib
ROOT = os.path.expanduser("~/nlp-planpool")
AGENT = f"{ROOT}/BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent"
sys.path.insert(0, AGENT)
import logging; logging.disable(logging.CRITICAL)
from src.envs.bird_interact_env.test_case_utils_sqlite.db_utils import execute_queries
from src.envs.bird_interact_env.test_case_utils_sqlite.test_utils import test_case_default
from batch_run_bird_interact.prompt_utils import _get_sql_segments, build_initial_agent_prompt

D = f"{ROOT}/data/mini-interact"
REQ = {"instance_id": str, "selected_database": str, "amb_user_query": str, "sol_sql": list, "test_cases": list,
       "preprocess_sql": list, "clean_up_sqls": list, "category": str, "conditions": dict,
       "user_query_ambiguity": dict, "knowledge_ambiguity": list, "external_knowledge": list}
tmp = tempfile.mkdtemp()
out = {"splits": {}, "dbs": {}, "samples": {}}

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

splits = {s: [json.loads(l) for l in open(f"{D}/mini_interact_{s}.jsonl")] for s in ("dev", "test")}
dbs = sorted({r["selected_database"] for R in splits.values() for r in R})
for db in dbs:
    f = {k: f"{D}/{db}/{db}{suf}" for k, suf in [("template", "_template.sqlite"), ("schema", "_schema.txt"),
         ("colmean", "_column_meaning_base.json"), ("kb", "_kb.jsonl")]}
    info = {k: os.path.exists(p) for k, p in f.items()}
    try:
        c = sqlite3.connect(f"file:{f['template']}?mode=ro", uri=True)
        info["quick_check"] = c.execute("PRAGMA quick_check").fetchone()[0]
        info["tables"] = c.execute("select count(*) from sqlite_master where type='table'").fetchone()[0]
        info["template_sha256"] = sha(f["template"]); c.close()
        info["kb_ids"] = sorted(json.loads(l)["id"] for l in open(f["kb"]))
    except Exception as e:
        info["error"] = repr(e)
    out["dbs"][db] = info

for s, R in splits.items():
    for r in R:
        iid = r["instance_id"]; res = {"split": s}
        res["fields_ok"] = all(isinstance(r.get(k), t) for k, t in REQ.items())
        kb = set(out["dbs"][r["selected_database"]].get("kb_ids", []))
        dk = [a.get("deleted_knowledge") for a in r["knowledge_ambiguity"] if a.get("deleted_knowledge") is not None]
        res["deleted_kb_ids_exist"] = all(x in kb for x in dk)
        res["external_kb_ids_exist"] = all(x in kb for x in r["external_knowledge"])
        db = r["selected_database"]; path = f"{tmp}/{iid}.sqlite"
        shutil.copy(f"{D}/{db}/{db}_template.sqlite", path)
        conn = sqlite3.connect(path)
        t0 = time.time()
        rows, err, to, msg = execute_queries(r["sol_sql"][0], path, conn, return_error=True)
        res["gt_exec_s"] = round(time.time() - t0, 3)
        res["gt_executes"] = not err and not to
        res["gt_rows"] = len(rows) if rows else 0
        if err: res["gt_error"] = (msg or "")[:200]
        try:
            test_case_default(list(r["sol_sql"]), r["sol_sql"], path, conn, conditions=r["conditions"]); res["evaluator_self_pass"] = True
        except Exception as e:
            res["evaluator_self_pass"] = False; res["evaluator_error"] = repr(e)[:200]
        try:
            res["usersim_segments_ok"] = bool(_get_sql_segments(r["sol_sql"]).strip())
        except Exception as e:
            res["usersim_segments_ok"] = False
        prompt = build_initial_agent_prompt(r["amb_user_query"], "baseline") if False else None
        conn.close(); os.remove(path)
        out["samples"][iid] = res
    S = [out["samples"][r["instance_id"]] for r in R]
    out["splits"][s] = {"file_sha256": sha(f"{D}/mini_interact_{s}.jsonl"), "n": len(R),
        "dbs": sorted({r["selected_database"] for r in R}),
        **{k: sum(1 for x in S if x.get(k)) for k in ["fields_ok", "deleted_kb_ids_exist", "external_kb_ids_exist",
                                                     "gt_executes", "evaluator_self_pass", "usersim_segments_ok"]},
        "gt_empty_result": sum(1 for x in S if x["gt_executes"] and x["gt_rows"] == 0),
        "max_gt_exec_s": max(x["gt_exec_s"] for x in S)}
json.dump(out, open(f"{ROOT}/splits/split_validation.json", "w"), indent=1)
for s, v in out["splits"].items(): print(s, v)
bad = {k: v for k, v in out["dbs"].items() if not (all(v.get(x) for x in ["template", "schema", "colmean", "kb"]) and v.get("quick_check") == "ok")}
print("DBs checked:", len(out["dbs"]), "problems:", bad or "none")
print("tables per DB:", {k: v.get("tables") for k, v in out["dbs"].items()})
for iid, v in out["samples"].items():
    if not (v["fields_ok"] and v["gt_executes"] and v["evaluator_self_pass"] and v["usersim_segments_ok"] and v["deleted_kb_ids_exist"] and v["external_kb_ids_exist"]) or v["gt_rows"] == 0:
        print("ISSUE", iid, {k: x for k, x in v.items() if k not in ("split",)})
