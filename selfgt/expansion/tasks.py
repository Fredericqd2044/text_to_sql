"""Expansion reference SQL (SELF-ANNOTATED, NOT official BIRD ground truth).

Each task: sql (reference), check(q) -> expected rows computed in Python from raw single-table
fetches, wrong (anchor, replacement) for the negative test, det_sql/limit for determinism,
confidence + notes (derivation). Sources: LiveSQLBench clear `query`, Mini-Interact annotation
snippets, DB knowledge base, schema/column meanings.
"""
import json
from collections import defaultdict


def J(s):
    return json.loads(s) if s else {}


TASKS = {}

# ----------------------------------------------------------------------------- credit_1
def _credit_1(q):
    r = [(i, a, l, a - l) for i, a, l in q("SELECT expemplref, totassets, totliabs FROM expenses_and_assets")]
    r.sort(key=lambda x: -x[3])
    return [(i, a, l, nw, 1 + sum(1 for y in r if y[3] > nw)) for i, a, l, nw in r[:10]]
TASKS["credit_1"] = dict(
    confidence="medium",
    notes="Net Worth = totassets - totliabs (KB 4 / snippet). Schema-linking snippet says FROM expenses_and_assets, so the ID is its key expemplref (no join). RANK() over net worth DESC per snippet; LIMIT 10.",
    sql="SELECT expemplref, totassets, totliabs, totassets - totliabs AS computed_networth, RANK() OVER (ORDER BY (totassets - totliabs) DESC) AS networth_rank FROM expenses_and_assets ORDER BY computed_networth DESC LIMIT 10",
    check=_credit_1, wrong=("LIMIT 10", "LIMIT 9"), limit=10,
    det_sql="SELECT totassets - totliabs, expemplref, totassets, totliabs, totassets - totliabs FROM expenses_and_assets ORDER BY 1 DESC")

# ----------------------------------------------------------------------------- crypto_1
def _crypto_1(q):
    node, snap = max(q("SELECT marketdatanode, quote_depth_snapshot FROM marketdata"), key=lambda x: x[0])
    s = J(snap); qu = s["quotes"]
    return [(s["metadata"]["exchnote"], s["metadata"]["timetrack"], (qu["askquote"] - qu["bidquote"]) / qu["midquote"] * 100)]
TASKS["crypto_1"] = dict(
    confidence="high",
    notes="Spread Percentage (KB 0) from JSON quotes. 'Most recent' per sort-ambiguity snippet ORDER BY marketdatanode DESC (all timetrack values are equal, so the timestamp cannot order them). Exchange code = metadata.exchnote, timestamp = metadata.timetrack.",
    sql="SELECT json_extract(quote_depth_snapshot, '$.metadata.exchnote') AS exchange_code, json_extract(quote_depth_snapshot, '$.metadata.timetrack') AS snapshot_time, (json_extract(quote_depth_snapshot, '$.quotes.askquote') - json_extract(quote_depth_snapshot, '$.quotes.bidquote')) / json_extract(quote_depth_snapshot, '$.quotes.midquote') * 100 AS spread_percentage FROM marketdata ORDER BY marketdatanode DESC LIMIT 1",
    check=_crypto_1, wrong=("ORDER BY marketdatanode DESC", "ORDER BY marketdatanode ASC"), limit=1,
    det_sql="SELECT marketdatanode, 1 FROM marketdata ORDER BY 1 DESC")

# ----------------------------------------------------------------------------- cybermarket_1
def _cyber_1(q):
    tx = {t: amt for t, amt in q("SELECT txregistry, payamtusd FROM transactions")}
    out = []
    for rid, fp, ltc, tcl, pc, idv, wa, wt, txref in q("SELECT riskregistry, fraudprob, linkedtxcount, txchainlen, profilecomplete, idverifyscore, wallage, wallturnrt, txref FROM riskanalysis"):
        tcr = tcl * 10 + ltc * 5 + fp * 100 - pc * 0.5 - idv * 0.5
        if tcr > 150 and wa < 30 and wt > 5 and ltc >= 3 and txref in tx:
            out.append((rid, tcr, txref, tx[txref]))
    return sorted(out, key=lambda x: -x[1])
TASKS["cybermarket_1"] = dict(
    confidence="medium",
    notes="TCR formula (KB 16 / snippet). Money Laundering Indicator filter from KB 23: TCR > 150, wallage < 30, wallturnrt > 5, linkedtxcount >= 3. Join riskanalysis.txref = transactions.txregistry (no NULL txref, so JOIN = LEFT JOIN). Ordered by TCR DESC.",
    sql="SELECT r.riskregistry, (r.txchainlen * 10) + (r.linkedtxcount * 5) + (r.fraudprob * 100) - (r.profilecomplete * 0.5) - (r.idverifyscore * 0.5) AS transaction_chain_risk, t.txregistry, t.payamtusd FROM riskanalysis r JOIN transactions t ON r.txref = t.txregistry WHERE (r.txchainlen * 10) + (r.linkedtxcount * 5) + (r.fraudprob * 100) - (r.profilecomplete * 0.5) - (r.idverifyscore * 0.5) > 150 AND r.wallage < 30 AND r.wallturnrt > 5 AND r.linkedtxcount >= 3 ORDER BY transaction_chain_risk DESC",
    check=_cyber_1, wrong=("idverifyscore * 0.5) > 150", "idverifyscore * 0.5) > 100"),
    sortkey="transaction_chain_risk")

# ----------------------------------------------------------------------------- disaster_1
def _disaster_1(q):
    out = []
    for h, u, c, a in q("SELECT hubregistry, hubutilpct, storecapm3, storeavailm3 FROM distributionhubs"):
        rur = (u / 100.0) * (c / (a + 1))
        out.append((h, rur, "High Utilization" if rur > 5 else "Low Utilization" if rur < 2 else "Moderate Utilization"))
    return sorted(out, key=lambda x: -x[1])
TASKS["disaster_1"] = dict(
    confidence="high",
    notes="RUR formula and classification thresholds exactly as snippets (KB 10). All hubs, ordered by RUR DESC (no NULLs, all REAL columns).",
    sql="SELECT hubregistry, (hubutilpct / 100.0) * (storecapm3 / (storeavailm3 + 1)) AS resource_utilization_ratio, CASE WHEN (hubutilpct / 100.0) * (storecapm3 / (storeavailm3 + 1)) > 5 THEN 'High Utilization' WHEN (hubutilpct / 100.0) * (storecapm3 / (storeavailm3 + 1)) < 2 THEN 'Low Utilization' ELSE 'Moderate Utilization' END AS utilization_assessment FROM distributionhubs ORDER BY resource_utilization_ratio DESC",
    check=_disaster_1, wrong=("> 5 THEN", "> 4 THEN"),
    sortkey="resource_utilization_ratio")

# ----------------------------------------------------------------------------- virtual_1
def _virtual_1(q):
    fans = {u: n for u, n in q("SELECT userregistry, nicklabel FROM fans")}
    mem = defaultdict(list)
    for f, k, s in q("SELECT memberfanpivot, membkind, spendusd FROM membershipandspending"):
        mem[f].append((k, s))
    out = []
    for f, gv, gt in q("SELECT interactfanpivot, giftvalusd, gifttot FROM interactions"):
        if f not in fans or gv is None or gt is None:
            continue
        giq = gv * gt / 100.0
        for k, s in mem.get(f, []):
            if giq > 50 and s is not None and s < 100 and k in ("Free", "Basic"):
                out.append((f, fans[f], giq, k))
    return sorted(out, key=lambda x: -x[2])
TASKS["virtual_1"] = dict(
    confidence="medium",
    notes="GIQ = giftvalusd * gifttot / 100 (KB 34, per interaction row as in snippet). Gift-Focused Supporter: GIQ > 50 AND spendusd < 100 (KB 49). Lower tier: membkind IN ('Free','Basic'). Joins fans-interactions-membership on fan id; output user id, nickname, GIQ, membership; GIQ DESC. A few fans have 2 interaction/membership rows, so row-level granularity is a (snippet-consistent) assumption.",
    sql="SELECT f.userregistry, f.nicklabel, ROUND(i.giftvalusd * i.gifttot / 100.0, 2) AS gift_impact_quotient, m.membkind FROM fans f JOIN interactions i ON i.interactfanpivot = f.userregistry JOIN membershipandspending m ON m.memberfanpivot = f.userregistry WHERE i.giftvalusd * i.gifttot / 100.0 > 50 AND m.spendusd < 100 AND m.membkind IN ('Free', 'Basic') ORDER BY i.giftvalusd * i.gifttot / 100.0 DESC",
    check=_virtual_1, wrong=("m.spendusd < 100", "m.spendusd < 1000"),
    det_sql="SELECT i.giftvalusd * i.gifttot / 100.0, f.userregistry, f.nicklabel, ROUND(i.giftvalusd * i.gifttot / 100.0, 2), m.membkind FROM fans f JOIN interactions i ON i.interactfanpivot = f.userregistry JOIN membershipandspending m ON m.memberfanpivot = f.userregistry WHERE i.giftvalusd * i.gifttot / 100.0 > 50 AND m.spendusd < 100 AND m.membkind IN ('Free', 'Basic') ORDER BY 1 DESC")

# ----------------------------------------------------------------------------- credit_4
def _credit_4(q):
    def cat(s):
        if 300 <= s <= 579: return 'Poor'
        if 580 <= s <= 669: return 'Fair'
        if 670 <= s <= 739: return 'Good'
        if 740 <= s <= 799: return 'Very Good'
        if 800 <= s <= 850: return 'Excellent'
        return 'Unknown'
    g = defaultdict(list)
    for (s,) in q("SELECT credscore FROM credit_and_compliance"):
        g[cat(s)].append(s)
    return [(k, len(v), round(sum(v) / len(v), 2)) for k, v in g.items()]
TASKS["credit_4"] = dict(
    confidence="high",
    notes="Credit Score Categories (KB 20) bands 300-579 Poor ... 800-850 Excellent over credit_and_compliance.credscore (1000 rows, 1000 distinct customers, no NULLs). Output category, count, ROUND(AVG,2). Unordered.",
    sql="SELECT CASE WHEN credscore BETWEEN 300 AND 579 THEN 'Poor' WHEN credscore BETWEEN 580 AND 669 THEN 'Fair' WHEN credscore BETWEEN 670 AND 739 THEN 'Good' WHEN credscore BETWEEN 740 AND 799 THEN 'Very Good' WHEN credscore BETWEEN 800 AND 850 THEN 'Excellent' ELSE 'Unknown' END AS credit_category, COUNT(*) AS customer_count, ROUND(AVG(credscore), 2) AS average_credscore FROM credit_and_compliance GROUP BY credit_category",
    check=_credit_4, wrong=("BETWEEN 580 AND 669", "BETWEEN 580 AND 659"))

# ----------------------------------------------------------------------------- cross_db_2
def _cross_db_2(q):
    g = defaultdict(int); n = 0
    for r, c in q("SELECT vendsecrate, contrstate FROM vendormanagement"):
        v = {'A': 4, 'B': 3, 'C': 2}.get(r, 1) * (1 if c == 'Active' else 0.5)
        g['High Risk' if v < 2 else 'Medium Risk' if v < 3 else 'Low Risk'] += 1; n += 1
    return sorted([(k, c, c * 100.0 / n) for k, c in g.items()], key=lambda x: -x[1])
TASKS["cross_db_2"] = dict(
    confidence="high",
    notes="VRI (KB 6) = rating score (A4,B3,C2,else 1) * (Active 1 else 0.5) per vendormanagement row; tiers <2 High, <3 Medium, else Low. Count and % of all vendors, count DESC (counts 585/239/176, no ties).",
    sql="WITH v AS (SELECT vendortrace, CASE WHEN vendsecrate = 'A' THEN 4 WHEN vendsecrate = 'B' THEN 3 WHEN vendsecrate = 'C' THEN 2 ELSE 1 END * CASE WHEN contrstate = 'Active' THEN 1 ELSE 0.5 END AS vri FROM vendormanagement), t AS (SELECT CASE WHEN vri < 2 THEN 'High Risk' WHEN vri < 3 THEN 'Medium Risk' ELSE 'Low Risk' END AS risk_tier FROM v) SELECT risk_tier, COUNT(*) AS vendor_count, ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM t), 2) AS percentage FROM t GROUP BY risk_tier ORDER BY vendor_count DESC",
    check=_cross_db_2, wrong=("WHEN vri < 3 THEN", "WHEN vri <= 3 THEN"),
    sortkey="vendor_count")

# ----------------------------------------------------------------------------- disaster_2
def _disaster_2(q):
    out = []
    for op, dsr, adh, dp, inv in q("SELECT o.opsregistry, t.deliverysuccessrate, t.avgdeliveryhours, t.distributionpoints, h.invaccpct FROM operations o JOIN transportation t ON t.transporthubref = o.opshubref JOIN distributionhubs h ON h.hubregistry = o.opshubref"):
        oei = (dsr / 100.0) * (1 - adh / 24.0) * (1 + dp / 10.0)
        out.append((op, round(oei, 2), oei, 'Yes' if dsr > 90 and inv > 95 and oei > 3 else 'No'))
    return [(a, b, d) for a, b, c, d in sorted(out, key=lambda x: -x[2])]
TASKS["disaster_2"] = dict(
    confidence="medium",
    notes="OEI (KB 11) from transportation; Operational Excellence: deliverysuccessrate>90 AND invaccpct>95 AND OEI>3 (snippet). Operation id = operations.opsregistry; transportation and hub joined via operations.opshubref (999 rows, 1:1; joining via event ref gives the same 999 pairs). OEI DESC, rounded 2; no exact OEI ties.",
    sql="SELECT o.opsregistry, ROUND((t.deliverysuccessrate / 100.0) * (1 - t.avgdeliveryhours / 24.0) * (1 + t.distributionpoints / 10.0), 2) AS oei, CASE WHEN t.deliverysuccessrate > 90 AND h.invaccpct > 95 AND (t.deliverysuccessrate / 100.0) * (1 - t.avgdeliveryhours / 24.0) * (1 + t.distributionpoints / 10.0) > 3 THEN 'Yes' ELSE 'No' END AS operational_excellence FROM operations o JOIN transportation t ON t.transporthubref = o.opshubref JOIN distributionhubs h ON h.hubregistry = o.opshubref ORDER BY (t.deliverysuccessrate / 100.0) * (1 - t.avgdeliveryhours / 24.0) * (1 + t.distributionpoints / 10.0) DESC",
    check=_disaster_2, wrong=("h.invaccpct > 95", "h.invaccpct > 50"),
    det_sql="SELECT (t.deliverysuccessrate / 100.0) * (1 - t.avgdeliveryhours / 24.0) * (1 + t.distributionpoints / 10.0), o.opsregistry FROM operations o JOIN transportation t ON t.transporthubref = o.opshubref ORDER BY 1 DESC")

# ----------------------------------------------------------------------------- cross_db_1
def _cross_db_1(q):
    rm = defaultdict(list); dp = defaultdict(list)
    for f, ra, ce in q("SELECT flowlink, riskassess, ctrleff FROM riskmanagement"): rm[f].append((ra, ce))
    for f, v, s in q("SELECT flowsign, volgb, datasense FROM dataprofile"): dp[f].append((v, s))
    out = []
    for (fid,) in q("SELECT recordregistry FROM dataflow"):
        for ra, ce in (rm.get(fid) or [(None, None)]):
            res = ra / ce if (ra is not None and ce not in (None, 0)) else 0
            for v, s in (dp.get(fid) or [(None, None)]):
                dsi = (v or 0) * {'High': 3, 'Medium': 2}.get(s, 1)
                out.append((fid, round(res, 2), round(dsi, 2), dsi))
    out.sort(key=lambda x: -x[3])
    return [r[:3] for r in out[:5]]
TASKS["cross_db_1"] = dict(
    confidence="medium",
    notes="RES = COALESCE(riskassess/NULLIF(ctrleff,0),0); DSI (KB 4) = COALESCE(volgb,0)*(High3/Medium2/else1). LEFT JOIN dataflow->riskmanagement, dataprofile (all flows kept). Top 5 by DSI DESC, both rounded 2. DSI top values all distinct (no tie at the cutoff).",
    sql="SELECT df.recordregistry AS flow_id, ROUND(COALESCE(rm.riskassess / NULLIF(rm.ctrleff, 0), 0), 2) AS risk_exposure_score, ROUND(COALESCE(dp.volgb, 0) * CASE WHEN dp.datasense = 'High' THEN 3 WHEN dp.datasense = 'Medium' THEN 2 ELSE 1 END, 2) AS data_sensitivity_index FROM dataflow df LEFT JOIN riskmanagement rm ON df.recordregistry = rm.flowlink LEFT JOIN dataprofile dp ON df.recordregistry = dp.flowsign ORDER BY COALESCE(dp.volgb, 0) * CASE WHEN dp.datasense = 'High' THEN 3 WHEN dp.datasense = 'Medium' THEN 2 ELSE 1 END DESC LIMIT 5",
    check=_cross_db_1, wrong=("THEN 3 WHEN dp.datasense = 'Medium' THEN 2 ELSE 1 END DESC", "THEN 1 WHEN dp.datasense = 'Medium' THEN 2 ELSE 3 END DESC"),
    limit=5,
    det_sql="SELECT COALESCE(dp.volgb, 0) * CASE WHEN dp.datasense = 'High' THEN 3 WHEN dp.datasense = 'Medium' THEN 2 ELSE 1 END, df.recordregistry FROM dataflow df LEFT JOIN riskmanagement rm ON df.recordregistry = rm.flowlink LEFT JOIN dataprofile dp ON df.recordregistry = dp.flowsign ORDER BY 1 DESC")

# ----------------------------------------------------------------------------- archeology_3
def _archeology_3(q):
    name = dict(q("SELECT zoneregistry, zonelabel FROM sites"))
    g = defaultdict(list)
    for z, t, h, l in q("SELECT zoneref, ambictemp, humepct, illumelux FROM scanenvironment"):
        g[z].append(100.0 - 2.5 * abs(t - 20.0) - abs((h - 50.0) / 2.0) ** 1.5 - 600.0 / (l + 100.0))
    return [(z, name[z], round(sum(v) / len(v), 2)) for z, v in g.items() if z in name]
TASKS["archeology_3"] = dict(
    confidence="high",
    notes="ESI (KB 7) = 100 - 2.5|temp-20| - |(hum-50)/2|^1.5 - 600/(lux+100), averaged per site over scanenvironment rows (1000 rows, 942 sites, no NULLs). Site code = zoneregistry, name = zonelabel. Unordered.",
    sql="SELECT si.zoneregistry AS site_code, si.zonelabel AS site_name, ROUND(AVG(100.0 - 2.5 * ABS(se.ambictemp - 20.0) - POWER(ABS((se.humepct - 50.0) / 2.0), 1.5) - 600.0 / (se.illumelux + 100.0)), 2) AS avg_esi FROM scanenvironment se JOIN sites si ON se.zoneref = si.zoneregistry GROUP BY si.zoneregistry, si.zonelabel",
    check=_archeology_3, wrong=("- 2.5 * ABS", "- 3.5 * ABS"))

# ----------------------------------------------------------------------------- cross_db_3
def _cross_db_3(q):
    out = []
    for fid, bw, sz, dur, sp, et in q("SELECT recordregistry, bwidthpct, datasizemb, durmin, successpct, errtally FROM dataflow"):
        if None in (bw, sz, dur) or dur == 0: continue
        bsi = bw * sz / dur
        dte = sp / (et + 1) if (sp is not None and et is not None and et + 1 != 0) else 0
        if bsi > 50 and dte < 1.0:
            out.append((fid, round(bsi, 2), round(dte, 2), bsi))
    out.sort(key=lambda x: -x[3])
    return [r[:3] for r in out[:10]]
TASKS["cross_db_3"] = dict(
    confidence="high",
    notes="BSI = bwidthpct*datasizemb/durmin; DTE (KB 0) = COALESCE(successpct/NULLIF(errtally+1,0),0); Overloaded: BSI>50 AND DTE<1.0. Top 10 by BSI DESC, rounded 2; top BSI values distinct (no cutoff tie).",
    sql="SELECT recordregistry AS flow_id, ROUND(bwidthpct * datasizemb / durmin, 2) AS bandwidth_saturation_index, ROUND(COALESCE(successpct / NULLIF(errtally + 1, 0), 0), 2) AS data_transfer_efficiency FROM dataflow WHERE bwidthpct * datasizemb / durmin > 50 AND COALESCE(successpct / NULLIF(errtally + 1, 0), 0) < 1.0 ORDER BY bwidthpct * datasizemb / durmin DESC LIMIT 10",
    check=_cross_db_3, wrong=("< 1.0 ORDER BY", "< 5.0 ORDER BY"),
    limit=10,
    det_sql="SELECT bwidthpct * datasizemb / durmin, recordregistry FROM dataflow WHERE bwidthpct * datasizemb / durmin > 50 AND COALESCE(successpct / NULLIF(errtally + 1, 0), 0) < 1.0 ORDER BY 1 DESC")

# ----------------------------------------------------------------------------- crypto_5
def _crypto_5(q):
    v = [r for (r,) in q("SELECT realline FROM accountbalances") if r is not None]
    p = sum(x for x in v if x > 0); n = sum(x for x in v if x < 0)
    return [(p, n, None if n == 0 else p / abs(n))]
TASKS["crypto_5"] = dict(
    confidence="high",
    notes="Realized PnL = accountbalances.realline (column meaning). Profit Factor (KB 34) = sum_positive / |sum_negative| (NULL if no losses). Single row: sum positive, sum negative, PF.",
    sql="WITH s AS (SELECT SUM(CASE WHEN realline > 0 THEN realline ELSE 0 END) AS sum_positive, SUM(CASE WHEN realline < 0 THEN realline ELSE 0 END) AS sum_negative FROM accountbalances) SELECT sum_positive, sum_negative, CASE WHEN sum_negative = 0 THEN NULL ELSE sum_positive / ABS(sum_negative) END AS profit_factor FROM s",
    check=_crypto_5, wrong=("realline", "unrealline"))

# ----------------------------------------------------------------------------- disaster_3
from decimal import Decimal, ROUND_HALF_UP
def _r2(x):
    # half-up on the shortest decimal repr (matches SQLite ROUND on values like 264.125)
    return float(Decimal(repr(x)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
def _disaster_3(q):
    out = []
    for e, d, a, h, c, r, rc in q("SELECT e.envhealthregistry, d.distregistry, d.affectedarea, d.haztype, e.carbontons, e.renewenergypct, e.recyclepct FROM environmentandhealth e JOIN disasterevents d ON e.envdistref = d.distregistry"):
        eif = c * (1 - r / 100.0) + (100 - rc) * 0.5
        out.append((e, d, a, h, _r2(eif), 'Sustainable' if eif < 50 else 'Moderate Impact' if eif < 100 else 'High Impact', eif))
    out.sort(key=lambda x: x[-1])
    return [x[:-1] for x in out]
TASKS["disaster_3"] = dict(
    confidence="high",
    notes="EIF (KB 16) = carbontons*(1-renewenergypct/100) + (100-recyclepct)*0.5; classes <50 Sustainable, <100 Moderate Impact, else High Impact (snippet). environmentandhealth JOIN disasterevents on envdistref (999 rows 1:1). EIF ASC; 999 distinct unrounded EIF values.",
    sql="SELECT e.envhealthregistry, d.distregistry, d.affectedarea, d.haztype, ROUND(e.carbontons * (1 - e.renewenergypct / 100.0) + (100 - e.recyclepct) * 0.5, 2) AS environmental_impact_factor, CASE WHEN e.carbontons * (1 - e.renewenergypct / 100.0) + (100 - e.recyclepct) * 0.5 < 50 THEN 'Sustainable' WHEN e.carbontons * (1 - e.renewenergypct / 100.0) + (100 - e.recyclepct) * 0.5 < 100 THEN 'Moderate Impact' ELSE 'High Impact' END AS environmental_impact_classification FROM environmentandhealth e JOIN disasterevents d ON e.envdistref = d.distregistry ORDER BY e.carbontons * (1 - e.renewenergypct / 100.0) + (100 - e.recyclepct) * 0.5 ASC",
    check=_disaster_3, wrong=("< 100 THEN 'Moderate Impact'", "< 150 THEN 'Moderate Impact'"),
    det_sql="SELECT e.carbontons * (1 - e.renewenergypct / 100.0) + (100 - e.recyclepct) * 0.5, e.envhealthregistry FROM environmentandhealth e JOIN disasterevents d ON e.envdistref = d.distregistry ORDER BY 1")
