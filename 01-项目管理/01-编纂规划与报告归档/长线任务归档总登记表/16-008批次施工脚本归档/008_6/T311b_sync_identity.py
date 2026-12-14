# -*- coding: utf-8 -*-
"""008-6 · T311b 派生层 title 同步：target_identity / target_set 第4章12行 title→选中题、title_version=2。
uid/path 不变（FR-022）。参数绑定（NFR-005）。写前 dbtool audit guard 已 PASS。
"""
import duckdb

DB = "04-现代研究文献/historical_claims_audit.duckdb"
SEL = {
"SS-0003368":"学位与修业年限","SS-0003369":"赫尔辛基大学计算机教学","SS-0003370":"教学机型的平台更替",
"SS-0003371":"学生资助与购机条件","SS-0003372":"学程错位与工程窗口","SS-0003373":"校方资料中的学制记载",
"SS-0003374":"早年、家世与求学起点","SS-0003375":"从医学到计算机","SS-0003376":"首门系统课程",
"SS-0003377":"购机与工程起跑","SS-0003378":"家庭与母语环境","SS-0003379":"行迹材料的交叉核验",
}
con = duckdb.connect(DB)
con.begin()
try:
    for uid, title in SEL.items():
        con.execute("UPDATE target_identity SET title=?, title_version=2, updated_at=now() WHERE target_uid=?", [title, uid])
        con.execute("UPDATE target_set SET title=? WHERE target_uid=?", [title, uid])
    con.commit()
except Exception:
    con.rollback(); raise

print("=== 校验 target_identity ===")
for r in con.execute("select target_uid,title,title_version from target_identity where target_uid in (select unnest(?)) order by target_uid",[list(SEL)]).fetchall():
    print(r)
print("=== 校验 target_set ===")
for r in con.execute("select target_uid,title from target_set where target_uid in (select unnest(?)) order by target_uid",[list(SEL)]).fetchall():
    print(r)
