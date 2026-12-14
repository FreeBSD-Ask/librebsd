# -*- coding: utf-8 -*-
"""008-7 · T311b 派生层 title 同步：target_identity / target_set 第 10 章 20 行 title→选中题、
title_version=2。uid/path 不变（FR-022）。参数绑定（NFR-005）。写前 dbtool audit guard 已 PASS。"""
import duckdb

DB = "04-现代研究文献/historical_claims_audit.duckdb"
SEL = {
"SS-0001144":"争议文献在报刊与邮件的存藏","SS-0001145":"机型与命名公案证据","SS-0001146":"时间线分歧点",
"SS-0001147":"讹变样例复原路径","SS-0001148":"裁断依据与未决之案","SS-0001149":"神话概念用语例",
"SS-0001150":"神话传说可证性标准","SS-0001151":"流行读物叙事结构","SS-0001152":"反思研究：口述与传说的工具",
"SS-0001153":"反思写作立场与对象","SS-0001154":"优先权主张出处","SS-0001155":"证据按一手二手分层",
"SS-0001156":"时间线对勘步骤","SS-0001157":"优先权争议裁断实例与本卷处理","SS-0001158":"裁断与登记并行",
"SS-0001159":"自反主张凭据","SS-0001160":"书写者位置、立场与卷首申明","SS-0001161":"史观映射落点",
"SS-0001162":"实证与自反并存","SS-0001163":"自反声明接受核查",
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
