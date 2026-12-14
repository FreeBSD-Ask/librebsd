# -*- coding: utf-8 -*-
"""008-6 · T314 组内自检（四判据）——指向组输出库 _g6（对齐 008-2 契约）。
覆盖：10 条人工候选均落 _g6.slot_assignment_g6；一致：V17.tsv==title_candidate 选中==target_identity.title；
可复算：Q20 与 match_score、verdict 与守序链；留痕：双评审+裁决+batch。
"""
import csv, duckdb, sys

MAIN = "04-现代研究文献/historical_claims_audit.duckdb"
G6   = "04-现代研究文献/historical_claims_audit_g6.duckdb"
TSV  = "05-卷册大纲/映射/title-design/V17.tsv"
BATCH_T = "008-6-t317-v17c4-20261206"
BATCH_C = "008-6-t301-v17c4-20261206"
FAIL = []

main = duckdb.connect(MAIN, read_only=True)
g6 = duckdb.connect(G6, read_only=True)

CAND = ["CL-4-107","CL-15-1320","CL-RM-031634","CL-RM-498854","CL-RM-499208",
        "CL-RM-497664","CL-RM-498082","CL-RM-064404","CL-3-00091","CL-RM-337539"]
got = [r[0] for r in g6.execute("select claim_id from slot_assignment_g6 where batch=? order by claim_id",[BATCH_C]).fetchall()]
if sorted(got) != sorted(CAND):
    FAIL.append(f"覆盖：判读 {len(got)}/10，缺 {set(CAND)-set(got)}")

def chain_verdict(t,e,a,f,p,l):
    if t<3 or l<3 or a<2 or (f<3):
        return "REJECTED"
    q20 = 5*t+5*e+3*a+3*f+2*p+2*l
    if q20>=80 and t>=4 and e>=4 and a>=4 and f>=4 and p>=4 and l==5:
        return "QUALIFIED"
    if t>=4 and l>=4 and (e<4 or p<4):
        return "NEEDS_EVIDENCE"
    if l==3:
        return "UNDECIDED"
    return "NEEDS_COMPLETION"

for cid,t,e,a,f,p,l,score,verdict in g6.execute(
    "select claim_id,t,e,a,f,p,l,match_score,verdict from slot_assignment_g6 where batch=? order by claim_id",[BATCH_C]).fetchall():
    q20 = 5*t+5*e+3*a+3*f+2*p+2*l
    if abs(float(score) - round(q20/100.0,4)) > 1e-9:
        FAIL.append(f"可复算：{cid} Q20={q20} score={score}")
    exp = chain_verdict(t,e,a,f,p,l)
    if exp != verdict:
        FAIL.append(f"守序链：{cid} 判={verdict} 复算={exp}")

sel = {r[0]: r[1] for r in g6.execute("select target_uid,title from title_candidate where batch=? and selected",[BATCH_T]).fetchall()}
if len(sel) != 12: FAIL.append(f"title_candidate 选中 {len(sel)}/12")
cnt = dict(g6.execute("select target_uid,count(*) from title_candidate where batch=? group by 1",[BATCH_T]).fetchall())
if any(v != 5 for v in cnt.values()) or len(cnt) != 12:
    FAIL.append(f"title_candidate 候选数异常 {cnt}")

with open(TSV, encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f, delimiter="\t"))
hdr = rows[0]; idx = {h:i for i,h in enumerate(hdr)}
v17c4_titles = [r[idx["title"]] for r in rows[1:] if r[2]=="4"]
if sorted(v17c4_titles) != sorted(sel.values()):
    FAIL.append(f"V17.tsv 第4章 title 与选中不一致：{set(v17c4_titles)^set(sel.values())}")
for r in rows[1:]:
    if r[2]=="4" and r[idx["status"]] != "final":
        FAIL.append(f"{r[0]} status≠final")

for uid,title in sel.items():
    ti = main.execute("select title,title_version from target_identity where target_uid=?",[uid]).fetchone()
    if not ti or ti[0] != title: FAIL.append(f"identity 不一致 {uid}: {ti}")
    elif ti[1] != 2: FAIL.append(f"identity title_version≠2 {uid}")
    ts = main.execute("select title from target_set where target_uid=?",[uid]).fetchone()
    if not ts or ts[0] != title: FAIL.append(f"target_set 不一致 {uid}: {ts}")

for r in g6.execute("select claim_id,reviewer_a,reviewer_b,adjudicator,criteria_ver,target_set_ver from slot_assignment_g6 where batch=?",[BATCH_C]).fetchall():
    if not all(r[1:]): FAIL.append(f"留痕缺 {r}")

print("=== T314 自检（_g6）===")
print(f"覆盖: {len(got)}/10；title_candidate 选中 {len(sel)}/12")
if FAIL:
    print(f"FAIL {len(FAIL)} 项：")
    for x in FAIL: print("  -", x)
    sys.exit(1)
print("四判据全 PASS（覆盖/一致/可复算/留痕）")
