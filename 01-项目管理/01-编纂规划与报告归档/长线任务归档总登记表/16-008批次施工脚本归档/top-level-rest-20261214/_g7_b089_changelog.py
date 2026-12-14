#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b089 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b089：12.4.3 填充（存档格式与校验和）"
content = (
    "008-7 第 89 批。12.4.3-存档格式与校验和 skeleton→filled（CL-4-265→SS-0001201；"
    "EV-DB-004026（block:1）／004027（block:49），源 SRC-ref:902；DOC_MINE ref902#1；CJK 1 260；2 blockquote 归一后逐字核过）。"
    "内容：Spinellis 记仓库以 Git 存储并托管 GitHub、旧 PDP-11 档案处理须从源码编译归档工具；"
    "立四类格式（容器／压缩／文档／版本库）、校验三用（完整性／同一性／可追溯）、工具配套、著录五项、格式从宽校验从严、多副本校验链。"
    "台账：supplement/V07.tsv 1 行（ref902#1）；exceptions/V07.tsv 12.4.3→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 FAIL 1（他线 V57 错位未跟踪件，U-17，非本批）；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()