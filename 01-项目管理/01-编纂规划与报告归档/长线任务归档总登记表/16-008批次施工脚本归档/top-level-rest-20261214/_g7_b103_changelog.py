#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b103 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b103：3.4.2 文章讲理、手册记用填充"
content = (
    "008-7 第 103 批。3.4.2-文章讲理、手册记用 skeleton→filled（CL-4-279→SS-0001020；"
    "EV-DB-004054/004055，源 SRC-ref:1646，block:0；DOC_MINE ref1646#0；CJK 1 225；2 blockquote 归一后逐字核过）。"
    "内容：Kernighan 文述研究领域与任职；论文章与手册两种文体、层级时态、交集、引用体例、作者署名、非高下之分。"
    "台账：supplement/V07.tsv 1 行（ref1646#0）；exceptions/V07.tsv 3.4.2→supplemented；fill_link 1 行（SS-0001020）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 复跑 0 FAIL（首跑瞬时 195 条并发读竞争，库完好）；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()