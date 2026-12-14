#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b080 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b080：12.2.4 填充（工具链的版本著录）"
content = (
    "008-7 第 80 批。12.2.4-工具链的版本著录 skeleton→filled（CL-4-256→SS-0001192；"
    "EV-DB-004008/004009，源 SRC-ref:902；DOC_MINE ref902#1；CJK 1 247；2 blockquote 归一后逐字核过）。"
    "内容：Spinellis 记仓库由自研软件合成 24 快照＋两遗留仓库＋现代 FreeBSD 仓库、经整理与处理重建为合成 Git 仓库；"
    "立著录六项（工具名／版本／输入／步骤／断点／可复现入口）与版本变更摘要、失败记录，使挖掘可复现、可追溯、可审计。"
    "台账：supplement/V07.tsv 1 行（ref902#1）；exceptions/V07.tsv 12.2.4→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()