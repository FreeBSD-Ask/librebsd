#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b108 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b108：4.2.1 贝尔系统自办机构刊物填充"
content = (
    "008-7 第 108 批。4.2.1-贝尔系统自办一份机构刊物 skeleton→filled（CL-4-284→SS-0001029；"
    "EV-DB-004064/004065，源 SRC-ref:1648，block:0；DOC_MINE ref1648#0；CJK 1 212；2 blockquote 归一后逐字核过）。"
    "内容：BSTJ 版权页与 UNIX 1978 专刊；论机构性质、专刊、移植实例、读者密度、三层意义、限度与利益关联、与 4.1.5 分工。"
    "台账：supplement/V07.tsv 1 行（ref1648#0）；exceptions/V07.tsv 4.2.1→supplemented；fill_link 1 行（SS-0001029）。"
    "OCR 致引文两处不匹配（July-August→Augusl、UNIX*），截断避开。ch4 余 16 skeleton。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()