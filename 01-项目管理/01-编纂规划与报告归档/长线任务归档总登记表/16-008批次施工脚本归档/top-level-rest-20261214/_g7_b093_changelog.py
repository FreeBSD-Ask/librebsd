#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b093 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b093：3.2.1 简装合订的早期文集填充"
content = (
    "008-7 第 93 批。3.2.1-简装合订的早期文集 skeleton→filled（CL-4-269→SS-0001009；"
    "EV-DB-004034/004035，源 SRC-ref:810，block:314；DOC_MINE ref810#314；CJK 1 215；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记用户组以非正式为共识、UNIX NEWS 一期 11 页混编机构介绍；论简装混编形制、著录之难、现场史料价值、预印/正式/再印三形、公藏私藏并陈、会讯册三位一体。"
    "台账：supplement/V07.tsv 1 行（ref810#314）；exceptions/V07.tsv 3.2.1→supplemented；fill_link 1 行（SS-0001009）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()