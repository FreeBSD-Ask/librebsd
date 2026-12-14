#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b086 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b086：12.3.5 填充（转向面的书目辑录，12.3 节完毕）"
content = (
    "008-7 第 86 批。12.3.5-转向面的书目辑录 skeleton→filled（CL-4-262→SS-0001198；"
    "EV-DB-004020/004021，源 SRC-ref:1636；DOC_MINE ref1636#14；CJK 1 229；2 blockquote 归一后逐字核过）。"
    "内容：Toomey 复原三问（环境不全可否补缺、软件完好可否用非同时代工具重建可执行体）移作书目取舍标准；"
    "立辑录六序（立问／分支／标准／版本／入库／未决）＋与卷级综述对接＋元层自陈。"
    "台账：supplement/V07.tsv 1 行（ref1636#14）；exceptions/V07.tsv 12.3.5→supplemented；fill_link 1 行。12.3 节 5/5 完毕。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()