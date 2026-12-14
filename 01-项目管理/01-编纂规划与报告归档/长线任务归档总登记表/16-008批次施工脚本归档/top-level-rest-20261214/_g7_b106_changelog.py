#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b106 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b106：3.4.5 正式出版物与内部文档的收档线填充（ch3 全部完毕）"
content = (
    "008-7 第 106 批。3.4.5-正式出版物与内部文档的收档线 skeleton→filled（CL-4-282→SS-0001023；"
    "EV-DB-004060/004061，源 SRC-ref:11328，block:0；DOC_MINE ref11328#0；CJK 1 211；2 blockquote 归一后逐字核过）。"
    "内容：1976 USG 版版本页出版身份与应用说明页用途属性；论文档线之辨（正式/内部双线收档）、标识之别、可引性、内部文档之思想史意义、数字化之扰、与 3.4.1 分工。抬头按 source_type=official_doc 作“官方文档”。"
    "台账：supplement/V07.tsv 1 行（ref11328#0）；exceptions/V07.tsv 3.4.5→supplemented；fill_link 1 行（SS-0001023）。ch3 20/20 全部完毕。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()