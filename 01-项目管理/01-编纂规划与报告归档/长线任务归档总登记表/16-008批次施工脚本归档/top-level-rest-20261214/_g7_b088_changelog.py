#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b088 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b088：12.4.2 填充（影像与全文的层级）"
content = (
    "008-7 第 88 批。12.4.2-影像与全文的层级 skeleton→filled（CL-4-264→SS-0001200；"
    "EV-DB-004024（block:15）／004025（block:16），源 SRC-ref:1636；DOC_MINE ref1636#15；CJK 1 319；2 blockquote 归一后逐字核过）。"
    "内容：Toomey 记 OCR 工序（约十人扫描、识别、目视校错）与 machine-readable and verified 后寻汇编器；"
    "立四层（影像／OCR／校对／源码）及各层错误源，论可计算性、保存成本、引文体例与“层级非价值等级”。"
    "台账：supplement/V07.tsv 1 行（ref1636#15）；exceptions/V07.tsv 12.4.2→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()