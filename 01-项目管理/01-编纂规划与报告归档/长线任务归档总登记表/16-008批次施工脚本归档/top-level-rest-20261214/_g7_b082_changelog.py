#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b082 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b082：12.3.1 填充（软件史转向的纲领文本）"
content = (
    "008-7 第 82 批。12.3.1-软件史转向的纲领文本 skeleton→filled（CL-4-258→SS-0001194；"
    "EV-DB-004012/004013，源 SRC-ref:1636；DOC_MINE ref1636#1；CJK 1 229；2 blockquote 归一后逐字核过）。"
    "内容：Toomey 记复原兼及“技术与哲学问题”、Spinellis 记数据集可用于 software archaeology；"
    "立三批纲领（软件考古实践报告／研究数据宣示／纪念性释出）与四条纲领（软件为历史对象、源码为一手史料、重建为史学方法、数据为公共基础设施），"
    "并与基础设施史／平台史并置，辨其未决（定义边界、成功案例偏置、版本引用）。"
    "台账：supplement/V07.tsv 1 行（ref1636#1）；exceptions/V07.tsv 12.3.1→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()