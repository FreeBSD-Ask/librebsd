#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b110 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b110：4.2.3 过刊馆藏与数字化现状填充"
content = (
    "008-7 第 110 批。4.2.3-过刊馆藏与数字化现状如何？ skeleton→filled（CL-4-286→SS-0001031；"
    "EV-DB-004068/004069，源 SRC-ref:1646，block:28；DOC_MINE ref1646#28；CJK 1 205；2 blockquote 归一后逐字核过）。"
    "内容：Kernighan 引用列表回溯 BSTJ 1979 卷二与 CACM 1975 过刊；论馆藏途径、数字化三途、三档可及性、保真之损、卷期之实、版权开放状态、与 4.2.1 分工。"
    "台账：supplement/V07.tsv 1 行（ref1646#28）；exceptions/V07.tsv 4.2.3→supplemented；fill_link 1 行（SS-0001031）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()