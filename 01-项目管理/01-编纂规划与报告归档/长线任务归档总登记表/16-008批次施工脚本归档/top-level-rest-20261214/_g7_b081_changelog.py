#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b081 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b081：12.2.5 填充（方法文献的引用格式；12.2 节 5/5）"
content = (
    "008-7 第 81 批。12.2.5-方法文献的引用格式 skeleton→filled（CL-4-257→SS-0001193；"
    "EV-DB-004010/004011，源 SRC-ref:902；DOC_MINE ref902#1；CJK 1 220；2 blockquote 归一后逐字核过）。"
    "内容：Spinellis 参考文献按作者-年份-题名-刊名-卷期-页码-DOI 格式；立三类引用（论文／数据集／工具）与版本分列"
    "（会议版 vs 期刊版、预印本 vs 正式版）、工具版本可引、格式择一而终、可核性要求。"
    "台账：supplement/V07.tsv 1 行（ref902#1）；exceptions/V07.tsv 12.2.5→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0。"
    "12.2 节 5/5 完毕；ch12 余 9 skeleton。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()