# -*- coding: utf-8 -*-
"""008-6 · T301 V17 第4章 claim 精判落库（双人盲判+裁决）。
reviewer_a=主会话初判；reviewer_b=独立子代理盲判（agent_42477767）；adjudicator=主会话裁决。
裁决依据（rubric §5.2）：五态分歧触发裁决；核 T 锚点（4=可唯一指定小节无需跨卷裁量）——V17（Minix 世界1987-1991）与 V18（Linux 形成1991-2026）边界，
"开始写 Linux"类 claim 落 4.2.4（购机/起跑）需跨卷裁量，T 取 3（多义）；L 取 3（可落位多义）。纯 Linux 技术/比较/安全事件 T<=2 判 REJECTED。
criteria=criteria_v0_20261206；target_set=target_set_v0_20261206。
"""
import duckdb
DB = "04-现代研究文献/historical_claims_audit.duckdb"
BATCH = "008-6-t301-v17c4-20261206"
CFG = "criteria_v0_20261206"; TSV = "target_set_v0_20261206"; JUDGE = "claimaudit-0.1.0-v1(008-6)"

# 裁决后：claim_id, target_uid, t,e,a,f,p,l, verdict, reason
ROWS = [
("CL-4-107",    "SS-0003377",4,4,4,4,4,4,"NEEDS_COMPLETION","COMPLETE_FIELDS"),
("CL-15-1320",  "SS-0003377",4,2,3,4,3,4,"NEEDS_EVIDENCE","REPAIR_PROVENANCE"),
("CL-RM-031634","SS-0003377",3,5,4,4,5,3,"UNDECIDED","SPLIT_TARGET"),
("CL-RM-498854","SS-0003377",3,5,4,4,5,3,"UNDECIDED","SPLIT_TARGET"),
("CL-RM-499208","SS-0003377",3,5,4,4,5,3,"UNDECIDED","SPLIT_TARGET"),
("CL-RM-497664","NONE",      2,3,4,4,3,1,"REJECTED","SPLIT_TARGET"),
("CL-RM-498082","NONE",      2,3,4,4,3,1,"REJECTED","SPLIT_TARGET"),
("CL-RM-064404","NONE",      2,4,4,4,4,2,"REJECTED","SPLIT_TARGET"),
("CL-3-00091",  "NONE",      1,4,4,4,4,1,"REJECTED","SPLIT_TARGET"),
("CL-RM-337539","NONE",      1,4,4,4,4,1,"REJECTED","SPLIT_TARGET"),
]
con = duckdb.connect(DB)
con.execute("DELETE FROM slot_assignment WHERE batch=?", [BATCH])
con.begin()
try:
    for cid,uid,t,e,a,f,p,l,verdict,reason in ROWS:
        q20 = 5*t+5*e+3*a+3*f+2*p+2*l
        score = round(q20/100.0, 4)
        con.execute("""INSERT INTO slot_assignment
          (claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code,criteria_ver,target_set_ver,judge_ver,batch,reviewer_a,reviewer_b,adjudicator,judged_at)
          VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,now())""",
          [cid,uid,score,t,e,a,f,p,l,verdict,reason,CFG,TSV,JUDGE,BATCH,"008-6-reviewer_a","agent_42477767","008-6-adjudicator"])
    con.commit()
except Exception:
    con.rollback(); raise
print("=== 落库校验 ===")
for r in con.execute("select claim_id,target_uid,match_score,t,e,a,f,p,l,verdict,reason_code from slot_assignment where batch=? order by claim_id",[BATCH]).fetchall():
    print(r)
from collections import Counter
print("verdict 分布:",Counter(r[8] for r in con.execute("select verdict from slot_assignment where batch=?",[BATCH]).fetchall()))
