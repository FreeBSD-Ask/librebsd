#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b064 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
row = con.execute("select max(id) from entries").fetchone()
next_id = (row[0] or 0) + 1
row2 = con.execute("select max(entry_order) from entries where date='2026-12-11'").fetchone()
next_order = (row2[0] or 0) + 1

summary = "008-7 g7-b064：13.3.1 填充（Salus 导论自报叙事单位与体裁）"
content = (
    "008-7 第 64 批。13.3.1-方法论引入的文献线索 skeleton→filled（CL-4-241→SS-0001214；"
    "EV-DB-003978/003979，动态取号 003977 已被他线占用；DOC_MINE ref810#54；CJK 1 300；2 blockquote 逐字核过）。"
    "内容：Salus 导论自报叙事单位（三群／五群两视角）与体裁（社会学叙事而非编程史），并声明各群“适当配重”；"
    "由此示范方法论文献线索的四类落点（导论、致谢与前言、脚注与书末说明、史学理论文献），并立“声明后须回正文抽查”的复核步。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.3.1→supplemented/doc_mine；fill_link 1 行。"
    "门禁：写前写后 claim 库 guard PASS、审计库 guard-path PASS（546 580 行）；43 件 V07 0 FAIL；"
    "39 件 V07 PASS（B3 命中 0）；37 件 L1 19 363=19 363；28／24／44 全 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) "
    "values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-11', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()