"""008-5 T302 四态判定（先只读算，确认分布后再写组库）。
范围：doubt2vol_g5.tsv 中 new_vols 为**单一卷且属本组八卷**的 doubt（clean 归属）。
规则（镜像 g9）：open→RETAIN；reclassified_*→REJECT；resolved+applied=1→PLACE(target=卷节点)；
resolved+applied∈{0,0.0,None}→CLOSE；PLACE 无 target→RETAIN。
basis: single-review-v0:{rule};old_vol=NN。
只读：仅打印分布，不写库。"""
import collections
import csv

import duckdb

G5_DB = "04-现代研究文献/historical_claims_audit_g5.duckdb"
DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
D2V = "script/_008_g5/doubt2vol_g5.tsv"
TARGETS = "05-卷册大纲/映射/targets.tsv"
MY_VOLS = {"1", "4", "13", "25", "35", "50", "65", "68"}

# vol_no -> 卷 node_id（targets.tsv level=vol）
vol2node = {}
with open(TARGETS, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        if r["level"] == "vol":
            vol2node[r["vol_no"]] = r["node_id"]

# 单一卷且属本组
scope = []
with open(D2V, encoding="utf-8") as fh:
    for r in csv.DictReader(fh, delimiter="\t"):
        vs = r["new_vols"].split(",") if r["new_vols"] else []
        if len(vs) == 1 and vs[0] in MY_VOLS:
            scope.append((r["doubt_id"], vs[0], r["path_gen"]))
print("单一卷且属本组 scope:", len(scope))

con = duckdb.connect(DOUBT_DB, read_only=True)
ids = ",".join("'" + d.replace("'", "''") + "'" for d, _, _ in scope)
recs = con.execute(
    f"SELECT id, resolution_status, outline_revision_applied, outline_path FROM doubts_to_resolve WHERE id IN ({ids})"
).fetchall()
con.close()
info = {r[0]: (r[1], r[2], r[3]) for r in recs}

OPEN = {"open"}
RECLASS = {"reclassified_evidence_unavailable", "reclassified_author_decision", "reclassified_writing_layer"}
dist = collections.Counter()
per_verdict_vol = collections.Counter()
rows_out = []
for did, vol, pg in scope:
    st, applied, op = info.get(did, (None, None, ""))
    if st in OPEN:
        verdict, tgt, rule = "RETAIN", "", "unresolved-retained"
    elif st in RECLASS:
        verdict, tgt, rule = "REJECT", "", st
    elif st == "resolved":
        av = str(applied)
        if av == "1.0" or av == "1":
            tgt = vol2node.get(vol, "")
            if tgt:
                verdict, rule = "PLACE", "resolved-outline-applied"
            else:
                verdict, tgt, rule = "RETAIN", "", "resolved-applied-no-target"
        else:
            verdict, tgt, rule = "CLOSE", "", "resolved-not-applied"
    else:
        verdict, tgt, rule = "RETAIN", "", "status-unknown"
    dist[verdict] += 1
    per_verdict_vol[(verdict, vol)] += 1
    rows_out.append((did, vol, verdict, tgt, st, str(applied), pg, rule))

print("四态分布:", dict(dist))
print("分卷×态:")
for (v_, vol), n in sorted(per_verdict_vol.items(), key=lambda kv: (int(kv[0][1]), kv[0][0])):
    print("  V%02d %s %d" % (int(vol), v_, n))
# status 覆盖检查：scope 是否有 id 在疑库缺失
missing = [d for d, _, _ in scope if d not in info]
print("疑库缺失 scope id:", len(missing))
print("samples:")
for r in rows_out[:8]:
    print("  ", r)