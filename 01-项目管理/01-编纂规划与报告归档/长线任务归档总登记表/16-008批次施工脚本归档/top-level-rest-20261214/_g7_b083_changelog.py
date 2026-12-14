#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b083 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b083：12.3.2 填充（基础设施史的进路）"
content = (
    "008-7 第 83 批。12.3.2-基础设施史的进路 skeleton→filled（CL-4-259→SS-0001195；"
    "EV-DB-004014/004015，源 SRC-ref:810；DOC_MINE ref810#470；CJK 1 240；2 blockquote 逐字核过）。"
    "内容：Salus 记 UUCP“因广泛使用而重要”与 1200 波特时代之后老化重写（HoneyDanBer）；"
    "立三进路（以用定质／以寿命为轴／以维护者为体）＋标准为语法、五问清单（谁用／用多久／谁维护／依何标准／何时老化）、"
    "运维痕迹为史料、断点与故障使隐形之物显形，并防单向技术决定论。"
    "台账：supplement/V07.tsv 1 行（ref810#470）；exceptions/V07.tsv 12.3.2→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()