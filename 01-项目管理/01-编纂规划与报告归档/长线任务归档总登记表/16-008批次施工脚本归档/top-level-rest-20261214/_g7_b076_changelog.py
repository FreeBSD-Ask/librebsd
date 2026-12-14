#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b076 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b076：12.1.3 填充（复原成果的四层著录）"
content = (
    "008-7 第 76 批。12.1.3-复原成果的著录体例 skeleton→filled（CL-4-252→SS-0001186；"
    "EV-DB-004000/004001，源 SRC-ref:1636；DOC_MINE ref1636#20；CJK 1 287；2 blockquote 逐字核过）。"
    "内容：Toomey 记内核清单转为 11 个有文档源文件、纸本清单与运行系统代码分列；据此立四层著录（版本／文件集／出处层级／性质），"
    "辨复原与释出（2008 TUHS 重建 vs 2002 Caldera 释出）分条，并附可复现入口与修订记录、与引用体例接榫。"
    "台账：supplement/V07.tsv 1 行（ref1636）；exceptions/V07.tsv 12.1.3→supplemented；fill_link 1 行。"
    "门禁：写后 claim 库 guard PASS、审计库 guard-path PASS（pre 槽未另起，已披露）；43 件 V07 0 FAIL；39 件 FAIL 0；"
    "37 件 L1 19 363=19 363；24 件 PASS；44 件 0；28 件 4 处属 V68 他线，不代改。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()