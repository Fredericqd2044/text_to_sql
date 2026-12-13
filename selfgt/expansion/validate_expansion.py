"""Validate expansion references (self-annotated, NOT official GT).

Per task, four checks (same as selfgt/validate.py) plus determinism:
  1. executes, non-empty            2. independent Python recomputation matches
  3. official evaluator accepts      4. a deliberately wrong variant is rejected
  5. determinism: for order=True, no exact ties in the sort key between differing rows;
     for LIMIT queries, no exact tie at the cut-off.
Python checks only fetch raw columns (SELECT col FROM one table) and do joins/arithmetic in Python.
Usage: python validate_expansion.py [task ...]   -> writes expansion_validation.json
"""
import json, os, shutil, sqlite3, sys, tempfile
ROOT = os.path.expanduser("~/nlp-planpool")
AGENT = f"{ROOT}/BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent"
sys.path.insert(0, AGENT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.envs.bird_interact_env.test_case_utils_sqlite.test_utils import test_case_default, preprocess_results  # noqa
from tasks import TASKS  # noqa

COND = {json.loads(l)["instance_id"]: json.loads(l)["conditions"] for l in open(f"{ROOT}/data/mini-interact/mini_interact.jsonl")}
tmp = tempfile.mkdtemp()


def close_rows(a, b, tol=1e-6):
    """Compare two row lists (order-sensitive) with float tolerance and whitespace-trimmed strings."""
    if len(a) != len(b):
        return False
    for ra, rb in zip(a, b):
        if len(ra) != len(rb):
            return False
        for x, y in zip(ra, rb):
            if isinstance(x, (int, float)) and isinstance(y, (int, float)) and x is not None and y is not None:
                if abs(x - y) > tol * max(1.0, abs(x), abs(y)):
                    return False
            elif (x.strip() if isinstance(x, str) else x) != (y.strip() if isinstance(y, str) else y):
                return False
    return True


def run(iid, t):
    db = iid.rsplit("_", 1)[0]
    path = f"{tmp}/{iid}.sqlite"; shutil.copy(f"{ROOT}/data/mini-interact/{db}/{db}_template.sqlite", path)
    conn = sqlite3.connect(path)
    q = lambda s: conn.execute(s).fetchall()
    rows = q(t["sql"])
    cond = COND[iid]
    exp = t["check"](q)
    if cond.get("order"):
        indep = close_rows(rows, exp)
    else:
        key = lambda r: tuple((str(x).strip() if isinstance(x, str) else (round(x, 6) if isinstance(x, float) else x)) for x in r)
        indep = close_rows(sorted(rows, key=lambda r: str(key(r))), sorted(exp, key=lambda r: str(key(r))))

    def ev(pred):
        try:
            test_case_default([pred], [t["sql"]], path, conn, conditions=cond); return True
        except Exception:
            return False
    self_ok = ev(t["sql"])
    old, new = t["wrong"]; assert old in t["sql"], f"{iid}: wrong-variant anchor not found"
    wrong_rejected = not ev(t["sql"].replace(old, new))

    det, det_note = True, "n/a"
    if t.get("sortkey") and not t.get("det_sql"):
        t["det_sql"] = f"SELECT {t['sortkey']}, * FROM ({t['sql']})"
    if t.get("det_sql"):  # rows of (sort_key, *output) in order, without LIMIT
        full = q(t["det_sql"])
        groups = {}
        for r in full:
            groups.setdefault(r[0], set()).add(tuple(preprocess_results([r[1:]])[0]))
        tied = [k for k, v in groups.items() if len(v) > 1]
        if t.get("limit"):
            k = t["limit"]
            det = len(full) <= k or full[k - 1][0] != full[k][0]
            det_note = f"limit {k}: cutoff tie={not det}"
            if cond.get("order"):
                top = [r[0] for r in full[:k]]
                det = det and not any(top.count(x) > 1 and len(groups[x]) > 1 for x in set(top))
        else:
            det = not tied
            det_note = f"exact tied sort keys between differing rows: {len(tied)}"
    ok = bool(rows) and indep and self_ok and wrong_rejected and det
    return {"rows": len(rows), "independent_match": indep, "evaluator_self_pass": self_ok,
            "wrong_variant_rejected": wrong_rejected, "deterministic": det, "determinism_note": det_note,
            "order": cond.get("order"), "valid": ok}


if __name__ == "__main__":
    names = sys.argv[1:] or list(TASKS)
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expansion_validation.json")
    report = json.load(open(out_path)) if os.path.exists(out_path) else {}
    for iid in names:
        try:
            r = run(iid, TASKS[iid])
        except Exception as e:
            r = {"valid": False, "error": f"{type(e).__name__}: {e}"}
        report[iid] = r
        print(iid, "VALID" if r["valid"] else "CHECK", {k: v for k, v in r.items() if k != "valid"})
    json.dump(report, open(out_path, "w"), indent=1)
