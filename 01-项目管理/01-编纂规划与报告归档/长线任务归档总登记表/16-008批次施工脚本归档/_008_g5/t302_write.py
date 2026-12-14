"""008-5 T302 四态落库（批 t302-g5-20261208b）：范围＝doubt2vol_g5.tsv 中与 MY_VOLS 交集非零的 doubt（触及集，真阳性；覆盖不全只漏不错列）。
规则（镜像 g9）：open→RETAIN；reclassified_*→REJECT；resolved+applied=1→PLACE(卷节点)；resolved+applied∈{0,0.0,None}→CLOSE；PLACE 无 target→RETAIN。
basis: single-review-v0:{rule};old_vol=NN;vols=..;coverage-partial。写组库 doubt_review_008_g5，guard 已 PASS，幂等（先删本批）。
"""
import collections
import csv
import datetime
import re

import duckdb

G5_DB = "04-现代研究文献/historical_claims_audit_g5.duckdb"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
D2V = "script/_008_g5/doubt2vol_g5.tsv"
TARGETS = "05-卷册大纲/映射/targets.tsv"
MY_VOLS = {"1", "4", "13", "25", "35", "50", "65", "68"}
BATCH = "t302-g5-20261208b"
CRIT = "criteria_v0_20261206"

vol2node = {}
with open(TARGETS, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["level"] == "vol":
            vol2node[r["vol_no"]] = r["node_id"]

# 触及集
scope = []
with open(D2V, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        vs = [v for v in (r["new_vols"].split(",") if r["new_vols"] else []) if v]
        mine = sorted({v for v in vs if v in MY_VOLS}, key=lambda x: int(x))
        if mine:
            scope.append((r["doubt_id"], vs, mine, r["path_gen"]))
print("触及集 scope:", len(scope))

con = duckdb.connect(DOUBT_DB, read_only=True)
ids = ",".join("'" + d.replace("'", "''") + "'" for d, _, _, _ in scope)
recs = con.execute(
    f"SELECT id, resolution_status, outline_revision_applied, outline_path FROM doubts_to_resolve WHERE id IN ({ids})"
).fetchall()
con.close()
info = {r[0]: (r[1], r[2], r[3]) for r in recs}

OPEN = {"open"}
RECLASS = {"reclassified_evidence_unavailable", "reclassified_author_decision", "reclassified_writing_layer"}
oldvol_pat = re.compile(r"第0*([0-9]+)卷")
dist = collections.Counter()
rows = []
for did, vs, mine, pg in scope:
    st, applied, op = info.get(did, (None, None, ""))
    m = oldvol_pat.search(op or "")
    old_vol = m.group(1) if m else ""
    target = vol2node.get(mine[0], "") if mine else ""
    if st in OPEN:
        verdict, rule = "RETAIN", "unresolved-retained"
    elif st in RECLASS:
        verdict, rule = "REJECT", st
    elif st == "resolved":
        av = str(applied)
        if av in ("1.0", "1"):
            if target:
                verdict, rule = "PLACE", "resolved-outline-applied"
            else:
                verdict, rule = "RETAIN", "resolved-applied-no-target"
        else:
            verdict, rule = "CLOSE", "resolved-not-applied"
    else:
        verdict, rule = "RETAIN", "status-unknown"
    dist[verdict] += 1
    basis = f"single-review-v0:{rule};old_vol={old_vol};vols={','.join(mine)};coverage-partial"
    rows.append((did, verdict, target, basis, CRIT, BATCH, datetime.datetime.now().replace(microsecond=0)))

print("四态分布(触及集):", dict(dist))
print("拟写行:", len(rows))

con = duckdb.connect(G5_DB)
con.execute("""CREATE TABLE IF NOT EXISTS doubt_review_008_g5(
 doubt_id VARCHAR PRIMARY KEY, verdict VARCHAR, target_uid VARCHAR,
 basis VARCHAR, criteria_ver VARCHAR, batch VARCHAR, reviewed_at TIMESTAMP)""")
con.execute("DELETE FROM doubt_review_008_g5 WHERE batch=?", [BATCH])
con.executemany("INSERT INTO doubt_review_008_g5 VALUES (?,?,?,?,?,?,?)", rows)
n = con.execute("SELECT count(*) FROM doubt_review_008_g5 WHERE batch=?", [BATCH]).fetchone()[0]
d2 = con.execute("SELECT verdict,count(*) FROM doubt_review_008_g5 WHERE batch=? GROUP BY 1 ORDER BY 1", [BATCH]).fetchall()
tot = con.execute("SELECT count(*) FROM doubt_review_008_g5").fetchone()[0]
print("written batch:", n, "dist:", d2, "table total:", tot)
con.close()