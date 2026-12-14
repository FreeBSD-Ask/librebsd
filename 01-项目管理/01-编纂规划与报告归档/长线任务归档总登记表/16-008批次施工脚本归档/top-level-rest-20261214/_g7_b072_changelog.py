#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b072 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b072：13.4.4 填充（USL 诉 BSD/386 案两段裁决与争议六栏登记）"
content = (
    "008-7 第 72 批。13.4.4-争议条目的登记方式 skeleton→filled（CL-4-249→SS-0001222；"
    "EV-DB-003994/003995；DOC_MINE ref810#962；CJK 1 279；2 blockquote 逐字核过）。"
    "内容：争议条目六栏（争议、双方各说、所据、裁决、残余未决、出处）；Salus 记 USL 诉 BSD/386 案两段裁决（版权：驳回“分发有限未放弃”；商业秘密：未证被窃用）分争点；"
    "法律裁决未及的史实争点（Ritchie/Thompson 是否处置草率、BTL 是否有意公开）留作开放，登记不等于裁决，须留复核入口与一手/二手之分。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.4.4→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；"
    "28／44 全 0；24 件本组面 0（4 处直角引号属 V08 他线，不代改）。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()