#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b085 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b085：12.3.4 填充（转向对本书的效应）"
content = (
    "008-7 第 85 批。12.3.4-转向对本书的效应 skeleton→filled（CL-4-261→SS-0001197；"
    "EV-DB-004018/004019，源 SRC-ref:810；DOC_MINE ref810#50；CJK 1 275；2 blockquote 归一后逐字核过）。"
    "内容：Salus 引 Das 语“simple, coherent ... pushes a few good ideas to the limit”与“Unix has influenced every operating system on sale today”；"
    "立七效应（纲目、史料观、写法、取舍边界、读者位置、未完成、与他卷分工），以三转向为方法自觉之来源。"
    "台账：supplement/V07.tsv 1 行（ref810#50）；exceptions/V07.tsv 12.3.4→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；44 件 0；28 件 V07 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()