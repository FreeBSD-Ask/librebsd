#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b113 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b113：4.1.1 会刊在通俗与学术之间填充"
content = (
    "008-7 第 113 批。4.1.1-会刊在通俗与学术之间 skeleton→filled（CL-4-289→SS-0001024；"
    "EV-DB-004074/004075，源 SRC-ref:810，block:270；DOC_MINE ref810#270；CJK 1 206；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记 CACM 编辑评 elegant 与六个月内安装三倍；论通俗与学术两面、中间之桥、栏目制度化、译介之能、择中之难、时点契合、与 4.1.5 分工。"
    "台账：supplement/V07.tsv 1 行（ref810#270）；exceptions/V07.tsv 4.1.1→supplemented；fill_link 1 行（SS-0001024）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()