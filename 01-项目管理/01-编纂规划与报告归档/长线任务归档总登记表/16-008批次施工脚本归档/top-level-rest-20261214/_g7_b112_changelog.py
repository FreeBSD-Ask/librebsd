#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b112 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b112：4.2.5 自述性既是史料价值也是证词填充（4.2 节完毕）"
content = (
    "008-7 第 112 批。4.2.5-自述性既是史料价值也是证词 skeleton→filled（CL-4-288→SS-0001033；"
    "EV-DB-004072（block:0）／004073（block:1），源 SRC-ref:1648；DOC_MINE ref1648#0；CJK 1 255；2 blockquote 归一后逐字核过）。"
    "内容：BSTJ 版权与商标；论内部视角、时点之近、机构立场、自利倾向、三法考订、个人/集体自述之别、反身之示、特性非缺陷。"
    "台账：supplement/V07.tsv 1 行（ref1648#0）；exceptions/V07.tsv 4.2.5→supplemented；fill_link 1 行（SS-0001033）。4.2 节 5/5 完毕。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()