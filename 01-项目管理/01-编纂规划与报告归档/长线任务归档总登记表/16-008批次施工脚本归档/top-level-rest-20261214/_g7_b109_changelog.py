#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b109 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b109：4.2.2 专号之外通信与器件论文另有去处填充"
content = (
    "008-7 第 109 批。4.2.2-专号之外，通信与器件论文另有去处 skeleton→filled（CL-4-285→SS-0001030；"
    "EV-DB-004066/004067，源 SRC-ref:810，block:1004；DOC_MINE ref810#1004；CJK 1 203；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记 BSTJ 1984 再出 UNIX 专号、商业出版始自 Gautier 1981；论 BSTJ 综合性质、UNIX 专号借位与连续、双轨出版、四线织体、按问题择线、与 4.1.5 分工。"
    "台账：supplement/V07.tsv 1 行（ref810#1004）；exceptions/V07.tsv 4.2.2→supplemented；fill_link 1 行（SS-0001030）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()