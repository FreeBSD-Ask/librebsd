#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b078 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b078：12.2.2 填充（文本挖掘的适用边界）"
content = (
    "008-7 第 78 批。12.2.2-文本挖掘的适用边界 skeleton→filled（CL-4-254→SS-0001190；"
    "EV-DB-004004/004005，源 SRC-ref:902 Spinellis 2017；DOC_MINE ref902#1；CJK 1 213；2 blockquote 归一后逐字核过）。"
    "内容：Spinellis 仓库覆盖 1972 起（5 000 行内核）至 2016 年（2 700 万行）、496 000 次提交／2 523 次合并；"
    "立四条边界（时间 1972 起不含 PDP-7、完整性 V2 碎片 vs V6 全本、表征源码层、方法工具假设），"
    "并主张与文档／口述互补、边界写法可操作（起止时间／完整性／材料类型）。"
    "台账：supplement/V07.tsv 1 行（ref902）；exceptions/V07.tsv 12.2.2→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()