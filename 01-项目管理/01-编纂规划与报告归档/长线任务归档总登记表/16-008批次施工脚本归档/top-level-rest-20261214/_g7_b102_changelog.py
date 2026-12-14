#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b102 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b102：3.4.1 随协议分发的文档集合与增补卷填充"
content = (
    "008-7 第 102 批。3.4.1-随软件协议分发的文档集合与增补卷 skeleton→filled（CL-4-278→SS-0001019；"
    "EV-DB-004052（block:0）／004053（block:1），源 SRC-ref:1646；DOC_MINE ref1646#0；CJK 1 204；2 blockquote 归一后逐字核过）。"
    "内容：Kernighan 记文档准备套件扩张、宏包定义版式文风；论随协议分发、增补卷形制、文档准备家族、版本、三层学术意义、计划与存世两本账、版权页。"
    "台账：supplement/V07.tsv 1 行（ref1646#0）；exceptions/V07.tsv 3.4.1→supplemented；fill_link 1 行（SS-0001019）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()