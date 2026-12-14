#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b077 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b077：12.1.4 填充（与原始档案的校验；12.1 节 5/5）"
content = (
    "008-7 第 77 批。12.1.4-与原始档案的校验 skeleton→filled（CL-4-253→SS-0001187；"
    "EV-DB-004002/004003，源 SRC-ref:1636；DOC_MINE ref1636#14；CJK 1 275；2 blockquote 清洗后逐字核过）。"
    "内容：Toomey 记 Bashkow《Study of Unix》1972 扫描件与 DeFelice 笔记之发现，及对清单可信度（有错、难判真跑过或二手重抄）的保留；"
    "立四层校验（档案来源／清单可信度／机型与手册／可执行件）与三级结论（已校／近似／存疑），并区分“档案所载”与“档案所示”、双向校验。"
    "台账：supplement/V07.tsv 1 行（ref1636#14）；exceptions/V07.tsv 12.1.4→supplemented；fill_link 1 行。"
    "引文清洗：ref1636 OCR 行末连字符（¬／- ）与弯撇号变体按读法清洗，归一后逐字核过。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0。"
    "12.1 节 5/5 完毕；ch12 余 13 skeleton。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()