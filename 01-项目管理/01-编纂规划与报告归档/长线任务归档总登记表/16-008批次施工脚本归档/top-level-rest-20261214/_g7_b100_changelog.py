#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b100 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b100：3.3.4 媒体报道为何滞后多年填充（第 100 批）"
content = (
    "008-7 第 100 批。3.3.4-媒体报道为何滞后多年？ skeleton→filled（CL-4-276→SS-0001017；"
    "EV-DB-004048/004049，源 SRC-ref:810，block:1004；DOC_MINE ref810#1004；CJK 1 245；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记 1984 出版喷发与英国首批 UNIX 书；论三因（无新闻点/商业未成/学术渠道分流）、双层滞后、传闻填真空、可见度取决于推广者、两条取材原则。"
    "台账：supplement/V07.tsv 1 行（ref810#1004）；exceptions/V07.tsv 3.3.4→supplemented；fill_link 1 行（SS-0001017）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()