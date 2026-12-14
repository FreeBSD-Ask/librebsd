# -*- coding: utf-8 -*-
"""008-6 U-08 收口：changelog 写入。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
today = "2026-12-08"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = "008-6 U-08：V12 补证链块形归一 187 处（抬头批次串去嵌套全角括号），V12 D1—D6 清零"

content = (
    "V12 树内 95 件、187 个 DOC_MINE 抬头批次串含嵌套全角括号，致 audit-supplement-chain 抬头正则 "
    "(?P<batch>[^）]+)）$ 在首个右括号处截断而判“块形不合规”。"
    "归一动作：批次串尾的全角括号注记改为中点连接（去括号、保留注记文字），只改抬头行批次字段，"
    "不动摘要、著录、等级与 CID；逐行断言归一后匹配严格正则且批次串内无左括号。"
    "结果：--check --vol V12 下全库块形不合规由 521 降至 337（V12 的 184 处清零），"
    "V12 归属 FAIL 由 751 降至 0（D1／D2／D3／D4／D6 全清）；"
    "全库剩 337 处属 V16／V18／V11／V07／V26／V10 等非本组卷，逐卷计数已披露，不在本批范围。"
    "门禁：outline-landing 19/19；第三十四件 0；第三十五件 A/B 0；第三十八件 3/3；"
    "第三十九件 47 项 1 FAIL（V64 尾“判读”×4，他线在途，非本批）；第二十四件 0；第二十八件 0；"
    "第六件 4 处占位 claim 为他线夹具；sync-baseline 零漂移；assemble-index 无漂移；"
    "sidecar 0；rule-dup 4/4；spec-pairing PASS；gate-registry 8/8。"
    "提交 748328419（95 件、+187/−187，pathspec-from-file 隔离他线暂存件）。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order,summary from entries where id=?", [new_id]).fetchall())
con.close()