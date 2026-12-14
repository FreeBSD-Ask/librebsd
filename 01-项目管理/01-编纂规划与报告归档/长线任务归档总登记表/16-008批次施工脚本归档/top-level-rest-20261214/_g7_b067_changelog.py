#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b067 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b067：13.3.4 填充（反例的三级处置）"
content = (
    "008-7 第 67 批。13.3.4-反例的分级处置办法 skeleton→filled（CL-4-244→SS-0001217；"
    "EV-DB-003984/003985；DOC_MINE ref810#28；CJK 1 200；2 blockquote 逐字核过）。"
    "内容：Salus 前言评既往前史“全不完全准确、部分大错、Greg Rose 演讲亦不完备”，"
    "据此立反例三级（遗漏／失准／大错）与三种处置力度（补／校／溯），并列同题检验、伪反例防误、留痕五栏与主说边界回写。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.3.4→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；"
    "37 件 L1 19 363=19 363；28／24／44 全 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()