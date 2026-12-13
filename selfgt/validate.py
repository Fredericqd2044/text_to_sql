"""Validate self-annotated reference SQL: execution, independent Python recomputation,
tie check for ordered tasks, and official-evaluator self/negative checks."""
import json, os, shutil, sqlite3, statistics, sys, tempfile
from collections import defaultdict

ROOT = os.path.expanduser("~/nlp-planpool")
AGENT = f"{ROOT}/BIRD-Interact/mini_interact/knowledge_based/mini_interact_agent"
sys.path.insert(0, AGENT)
from src.envs.bird_interact_env.test_case_utils_sqlite.test_utils import test_case_default  # noqa

REF = json.load(open(f"{ROOT}/selfgt/reference_sql.json"))
TEMPLATE = f"{ROOT}/data/mini-interact/alien/alien_template.sqlite"
tmp = tempfile.mkdtemp(); db = f"{tmp}/alien.sqlite"; shutil.copy(TEMPLATE, db)
conn = sqlite3.connect(db)
q = lambda s: conn.execute(s).fetchall()
def use_db(name):  # switch the global connection to a fresh copy of <name>
    global db, conn
    db = f"{tmp}/{name}.sqlite"; shutil.copy(f"{ROOT}/data/mini-interact/{name}/{name}_template.sqlite", db)
    conn = sqlite3.connect(db)
close = lambda a, b: abs(a - b) < 1e-9

# Raw rows for independent recomputation
sig = q("""SELECT s.signalregistry, s.snrratio, s.noisefloordbm, s.bwhz, s.centerfreqmhz, s.freqdrifthzs,
                  o.weathprofile, t.observstation, p.techsigprob, p.natsrcprob, p.sigunique, p.anomscore, p.artsrcprob
           FROM signals s JOIN telescopes t ON s.telescref=t.telescregistry
           JOIN observatories o ON o.observstation=t.observstation
           JOIN signalprobabilities p ON p.signalref=s.signalregistry""")
def tols(r):  # mimic SQLite integer division when anomscore is int
    a = r[11]; adj = (a // 10) if isinstance(a, int) else a / 10
    return r[8] * (1 - r[9]) * r[10] * (0.5 + adj)

def check(iid, rows):
    if iid == "alien_1":
        g = defaultdict(list)
        for r in sig: g[r[6]].append(r[1] - 0.1 * abs(r[2]))
        exp = sorted([(k, sum(v)/len(v), statistics.median(v), sum(x > 0 for x in v)) for k, v in g.items()], key=lambda x: -x[1])
        return len(rows) == len(exp) and all(a[0] == b[0] and close(a[1], b[1]) and close(a[2], b[2]) and a[3] == b[3] for a, b in zip(rows, exp))
    if iid == "alien_2":
        g = defaultdict(list)
        for r in sig:
            v = tols(r); g["Low" if v < 0.25 else "Medium" if v < 0.75 else "High"].append(r)
        exp = {k: (len(v), sum(x[3]/(x[4]*1e6) for x in v)/len(v), statistics.pstdev([x[11] for x in v])) for k, v in g.items()}
        return len(rows) == len(exp) and all(r[1] == exp[r[0]][0] and close(r[2], exp[r[0]][1]) and abs(r[3] - exp[r[0]][2]) < 1e-6 for r in rows)
    if iid == "alien_3":
        obs = q("SELECT observstation, lunarstage, lunardistdeg, atmostransparency FROM observatories")
        exp = {o[0]: ((1 - o[2]/180) * (1 - o[3])) for o in obs}
        return len(rows) == len(obs) and all(close(r[2], exp[r[0]]) and r[3] == int(exp[r[0]] > 0.5) for r in rows)
    if iid == "alien_4":
        ts = [r for r in sig if r[8] > 0.7 and r[9] < 0.3 and r[12] < 50 and r[3]/(r[4]*1e6) < 0.001]
        g = defaultdict(list)
        for r in ts: g[r[7]].append(r)
        return len(rows) == len(g) and all(r[1] == len(g[r[0]]) and close(r[2], sum(map(tols, g[r[0]]))/r[1]) and close(r[4], 100*r[1]/len(ts)) for r in rows)
    if iid == "credit_3":
        raw = q("SELECT c.clientref, e.investamt, e.totassets, b.chaninvdatablock FROM core_record c JOIN expenses_and_assets e ON e.expemplref=c.coreregistry JOIN bank_and_transactions b ON b.bankexpref=e.expemplref")
        exp = set()
        for i, amt, tot, blob in raw:
            inv = (json.loads(blob) if blob else {}).get("invcluster", {}) or {}
            if inv.get("investport") in ("Moderate", "Aggressive") and inv.get("investexp") == "Extensive" and amt > 0.3 * tot:
                exp.add((i, amt, tot))
        return set(rows) == exp
    if iid == "polar_7":
        raw = q("SELECT pwrbatteqref, energyefficiencypercent, powersource FROM powerbattery")
        m = {"Solar": 1.5, "Wind": 1.5, "Hybrid": 1.2, "Battery": 1.0, "Diesel": 0.7}
        exp = {r[0]: r[1] * m.get(r[2], 0) for r in raw}
        return len(rows) == len(raw) and all(close(r[3], exp[r[0]]) for r in rows)
    if iid == "alien_8":
        exp = set()
        for r in sig:
            bfr = r[3]/(r[4]*1e6)
            if bfr < 0.001 and r[5] < 1.0:
                exp.add((r[0], "Strong NTM" if bfr < 0.0001 and r[5] < 0.1 else "Moderate NTM" if bfr < 0.0005 and r[5] < 0.5 else "Not NTM"))
        return {(r[0], r[4]) for r in rows} == exp

def ties(rows, col):  # equal sort keys after the evaluator's 2-dp rounding
    keys = [round(r[col], 2) if isinstance(r[col], float) else r[col] for r in rows]
    return len(keys) - len(set(keys))

COND = {json.loads(l)["instance_id"]: json.loads(l)["conditions"] for l in open(f"{ROOT}/data/mini-interact/mini_interact.jsonl")}
WRONG = {"alien_1": ("ORDER BY avg_snqi DESC", "ORDER BY avg_snqi ASC"),
         "alien_2": ("< 0.25", "< 0.30"),
         "alien_3": ("> 0.5", "> 0.4"),
         "alien_4": ("p.artsrcprob < 50", "p.artsrcprob < 40"),
         "alien_8": ("< 1.0", "< 0.9"),
         "credit_3": ("> 0.3 * e.totassets", "> 0.4 * e.totassets"),
         "polar_7": ("* 1.2", "* 1.25")}
SORTCOL = {"alien_1": 1, "alien_3": 2, "alien_4": 1}
ok_all = True
for iid, item in REF.items():
    if iid.startswith("_") or item.get("status") != "validated": continue
    use_db(iid.rsplit("_", 1)[0])
    sql = item["sql"]; rows = q(sql)
    indep = check(iid, rows)
    def ev(pred):
        try: test_case_default([pred], [sql], db, conn, conditions=COND[iid]); return True
        except Exception: return False
    self_ok, neg_fail = ev(sql), not ev(sql.replace(*WRONG[iid]))
    t = ties(rows, SORTCOL[iid]) if COND[iid].get("order") and iid in SORTCOL else "n/a"
    ok = bool(rows) and indep and self_ok and neg_fail
    ok_all &= ok
    print(f"{iid}: rows={len(rows)} independent_match={indep} evaluator_self_pass={self_ok} "
          f"wrong_variant_rejected={neg_fail} order={COND[iid].get('order')} tied_sort_keys={t} -> {'VALID' if ok else 'CHECK'}")
    print("   sample:", rows[:2])
print("ALL VALID" if ok_all else "SOME NEED REVIEW")
