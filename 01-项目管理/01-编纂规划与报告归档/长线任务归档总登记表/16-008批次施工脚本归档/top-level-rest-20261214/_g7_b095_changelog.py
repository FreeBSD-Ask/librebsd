#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b095 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b095：3.2.3 报告人多出自大学填充"
content = (
    "008-7 第 95 批。3.2.3-报告人多出自大学 skeleton→filled（CL-4-271→SS-0001011；"
    "EV-DB-004038（block:314）／004039（block:330），源 SRC-ref:810；DOC_MINE ref810#314；CJK 1 262；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记邮寄名单以大学为主、格拉斯哥 Kilgour 发起英国用户组；论三重成因（学术许可/研究生人力/校园会议）、少数者意义、时变曲线、名单下限与机构代个人两误、学生作者、与 ch5 分工。"
    "台账：supplement/V07.tsv 1 行（ref810#314）；exceptions/V07.tsv 3.2.3→supplemented；fill_link 1 行（SS-0001011）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()