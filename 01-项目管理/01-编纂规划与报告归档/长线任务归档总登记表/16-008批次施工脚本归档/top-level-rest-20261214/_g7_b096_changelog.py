#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b096 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b096：3.2.4 会员限定与限量发行填充"
content = (
    "008-7 第 96 批。3.2.4-会员限定发行、印数有限的发行面 skeleton→filled（CL-4-272→SS-0001012；"
    "EV-DB-004040/004041，源 SRC-ref:810，block:330；DOC_MINE ref810#330；CJK 1 321；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记 40 人研讨会与 DECUS UK 付复印邮资；论会员限定、印数、补贴经济、三后果、四跳传播、再印本、限量非保密、与 3.2.1 形制分工。"
    "台账：supplement/V07.tsv 1 行（ref810#330）；exceptions/V07.tsv 3.2.4→supplemented；fill_link 1 行（SS-0001012）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()