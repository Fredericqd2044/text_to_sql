"""Pre-registered, outcome-blind categorization of the 80 dev tasks.

    python splits/categorize_dev.py        -> splits/dev_categories.json, splits/DEV_CATEGORIES.md

The inputs are ONLY the dataset record (annotations, reference SQL, conditions), the public schema file,
and splits/split_validation.json. No run outputs are read. Thresholds are fixed constants defined below,
not tuned. The output is hashed into checkpoints/dev_categories.sha256 so that later analysis can verify
the categories were not changed after the outcomes were seen.

Note on blindness: pilot10_v2 and pilot10_v3 outcomes for the 10 pilot tasks were already seen when
these criteria were written; outcomes for the other 70 tasks and the full-dev run were not.
The criteria are generic (counts and SQL features) and reference no individual task.
"""
import json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEV = f"{ROOT}/data/mini-interact/mini_interact_dev.jsonl"
VAL = json.load(open(f"{ROOT}/splits/split_validation.json"))
PILOT = set(l.strip() for l in open(f"{ROOT}/splits/dev_pilot10.txt") if l.strip())

# ---- frozen criteria ----------------------------------------------------------------------------
AMB_BINS = [(0, 2, "low(<=2)"), (3, 3, "mid(3)"), (4, 99, "high(>=4)")]          # critical + knowledge ambiguities
SQL_BINS = [(0, 4, "simple(<=4)"), (5, 9, "medium(5-9)"), (10, 999, "complex(>=10)")]  # sql_complexity score
CLAR_BINS = [(0, 1, "0-1 formula items"), (2, 2, "2 formula items"), (3, 99, ">=3 formula items")]
# v2 of this rule (before any full-dev outcome): v1 = any-formula/value/mapping put 74/80 tasks in one cell
DB_BINS = [(0, 9, "small(<=9 tables)"), (10, 11, "medium(10-11)"), (12, 99, "large(>=12)")]
ARITH = re.compile(r"[\w)\]]\s*[*/]\s*[\w(]|[\w)]\s*[-+]\s*\(|\b(SQRT|LN|LOG|EXP|POWER|ABS|STDDEV|AVG|SUM)\s*\(", re.I)
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])")

def sql_features(sql):
    s = re.sub(r"'(?:[^']|'')*'", "''", sql)  # drop string literals
    u = s.upper()
    f = dict(joins=len(re.findall(r"\bJOIN\b", u)),
             ctes=len(re.findall(r"\bAS\s*\(\s*SELECT\b", u)) if re.match(r"\s*WITH\b", u) else 0,
             subqueries=max(0, len(re.findall(r"\bSELECT\b", u)) - 1),
             windows=len(re.findall(r"\bOVER\s*\(", u)),
             group_by=len(re.findall(r"\bGROUP\s+BY\b", u)),
             case=len(re.findall(r"\bCASE\b", u)),
             json_ops=len(re.findall(r"->>?|JSON_EXTRACT", u)),
             set_ops=len(re.findall(r"\b(UNION|INTERSECT|EXCEPT)\b", u)),
             tokens=len(re.findall(r"\w+", s)))
    f["score"] = (f["joins"] + 2 * f["ctes"] + f["subqueries"] + 2 * f["windows"] + f["group_by"]
                  + min(f["case"], 3) + min(f["json_ops"], 3) + 2 * f["set_ops"] + f["tokens"] // 100)
    return f

def db_features(db):
    txt = open(f"{ROOT}/data/mini-interact/{db}/{db}_schema.txt").read()
    tables = re.findall(r'CREATE TABLE "?(\w+)"?\s*\((.*?)\n\);', txt, re.S)
    cols = sum(len([l for l in body.splitlines() if re.match(r"\s*\w+ \w", l) and not re.match(r"\s*(PRIMARY|FOREIGN|UNIQUE|CONSTRAINT)", l)]) for _, body in tables)
    return dict(tables=len(tables), columns=cols, json_columns=len(re.findall(r"\bjsonb?\b", txt, re.I)),
                foreign_keys=len(re.findall(r"FOREIGN KEY", txt)))

def binname(v, bins): return next(n for lo, hi, n in bins if lo <= v <= hi)

out = {}
for line in open(DEV):
    d = json.loads(line); i = d["instance_id"]
    crit = d["user_query_ambiguity"].get("critical_ambiguity", []); ka = d.get("knowledge_ambiguity") or []
    nonc = d["user_query_ambiguity"].get("non_critical_ambiguity", [])
    types = Counter(a["type"] for a in crit)
    n_amb = len(crit) + len(ka)
    masked = [a for a in crit if a.get("is_mask")] + [a for a in ka if a.get("is_mask")]
    n_formula = sum(bool(ARITH.search(a.get("sql_snippet") or "")) for a in crit + ka)
    clar = binname(n_formula, CLAR_BINS)
    # ambiguity-type group (precedence: schema > intent/semantic/lexical > knowledge-only)
    if types.get("schema_linking_ambiguity"): agroup = "schema-linking involved"
    elif any(types.get(t) for t in ("intent_ambiguity", "semantic_ambiguity", "lexical_ambiguity")): agroup = "intent/semantic involved"
    else: agroup = "knowledge-only"
    gt = d["sol_sql"][0] if isinstance(d["sol_sql"], list) else d["sol_sql"]
    sf = sql_features(gt); dbf = db_features(d["selected_database"])
    sv = VAL["samples"].get(i, {})
    artifacts = []
    if not sv.get("evaluator_self_pass", True): artifacts.append("gt_fails_own_evaluator")
    if i in VAL.get("known_defects", {}): artifacts.append("known_defect")
    if i in VAL.get("time_dependent_gt", {}).get("dev", []): artifacts.append("time_dependent_gt")
    if d.get("conditions", {}).get("order"): artifacts.append("order_sensitive")
    if (sv.get("gt_rows") or 0) == 1: artifacts.append("single_row_result")
    out[i] = dict(db=d["selected_database"], pilot10=i in PILOT,
                  n_critical=len(crit), n_knowledge=len(ka), n_noncritical=len(nonc), n_ambiguity=n_amb,
                  ambiguity_bin=binname(n_amb, AMB_BINS), ambiguity_types=dict(types), ambiguity_group=agroup,
                  n_masked=len(masked), n_formula_items=n_formula, clarification_requirement=clar,
                  noncritical_types=dict(Counter(a["type"] for a in nonc)),
                  sql=sf, sql_bin=binname(sf["score"], SQL_BINS),
                  db_features=dbf, db_bin=binname(dbf["tables"], DB_BINS),
                  high_level=bool(d.get("high_level")), evaluation_flags=artifacts,
                  gt_evaluable=bool(sv.get("evaluator_self_pass", True)) and i not in VAL.get("known_defects", {}))

json.dump(out, open(f"{ROOT}/splits/dev_categories.json", "w"), indent=1, sort_keys=True)
md = ["# Dev task categories (pre-registered, outcome-blind)\n",
      "Generated by `splits/categorize_dev.py`; hash in `checkpoints/dev_categories.sha256`. The criteria are in the script header and constants.\n",
      "| dimension | definition |", "|---|---|",
      "| ambiguity count | critical user-query ambiguities + knowledge ambiguities (this count also sets the interaction budget). Bins " + ", ".join(n for *_, n in AMB_BINS) + " |",
      "| ambiguity group | the task has ≥1 schema_linking (critical) → *schema-linking involved*; otherwise ≥1 intent/semantic/lexical → *intent/semantic involved*; otherwise *knowledge-only* |",
      "| clarification requirement | number of critical + knowledge ambiguities whose annotated SQL snippet contains arithmetic (a formula the agent must obtain exactly). Bins " + ", ".join(n for *_, n in CLAR_BINS) + ". The first rule (any formula / value / mapping) put 74 of 80 tasks in one cell and was replaced on the feature distribution alone, before any full-dev outcome was seen |",
      "| SQL complexity | score = joins + 2·CTEs + subqueries + 2·window fns + GROUP BYs + min(CASE,3) + min(JSON ops,3) + 2·set ops + tokens/100. Bins " + ", ".join(n for *_, n in SQL_BINS) + " |",
      "| DB complexity | number of tables in the public schema. Bins " + ", ".join(n for *_, n in DB_BINS) + " |",
      "| evaluation flags | gt_fails_own_evaluator, known_defect, time_dependent_gt, order_sensitive, single_row_result (from split_validation.json + conditions) |\n"]
for dim in ("ambiguity_bin", "ambiguity_group", "clarification_requirement", "sql_bin", "db_bin"):
    c = Counter(v[dim] for v in out.values()); cp = Counter(v[dim] for v in out.values() if v["pilot10"])
    md.append(f"- **{dim}**: " + ", ".join(f"{k} {n} (pilot {cp.get(k,0)})" for k, n in sorted(c.items())))
fl = Counter(f for v in out.values() for f in v["evaluation_flags"])
md.append("- **evaluation flags**: " + ", ".join(f"{k} {n}" for k, n in sorted(fl.items())))
md.append("\n## Pre-registered hypotheses (stated before the full-dev outcomes)\n")
md += ["H1. Gains of PLANPOOL/V1 over Baseline are larger on high-ambiguity tasks than on low-ambiguity tasks.",
       "H2. Gains grow with the number of formula items the agent must obtain from the user.",
       "H3. On complex-SQL tasks all methods are near floor, so these tasks cannot show a method difference (the non-discriminative tasks).",
       "H4. Among failed runs, a recurring share loses facts the user stated (lost clarified fact), returns the wrong output columns, or returns an empty result: the patterns V2 targets.",
       "\nSubgroup analyses are exploratory: cells are small, so they are reported with intervals and without significance claims."]
open(f"{ROOT}/splits/DEV_CATEGORIES.md", "w").write("\n".join(md) + "\n")
print("\n".join(md))
