#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b107 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b107：4.1.5 期刊与会议文献补位填充"
content = (
    "008-7 第 107 批。4.1.5-期刊与会议文献彼此补位，各管一段 skeleton→filled（CL-4-283→SS-0001028；"
    "EV-DB-004062（block:0）／004063（block:3），源 SRC-ref:1648；DOC_MINE ref1648#0；CJK 1 212；2 blockquote 归一后逐字核过）。"
    "内容：BSTJ 1978 专刊记 Johnson 与 Ritchie 论文与可移植性立场；论 CACM 1974 首论（宣告）与 BSTJ 1978 专刊（经验）之互补、读者面、篇幅密度、时点序、影响之异。"
    "台账：supplement/V07.tsv 1 行（ref1648#0）；exceptions/V07.tsv 4.1.5→supplemented；fill_link 1 行（SS-0001028）。H1 初打错已修。ch4 余 17 skeleton。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()