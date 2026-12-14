#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b090 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b090：12.4.5 填充（数字化面著录规范，ch12 全部完毕）"
content = (
    "008-7 第 90 批。12.4.5-数字化面的著录规范 skeleton→filled（CL-4-266→SS-0001203；"
    "EV-DB-004028（block:51）／004029（block:66），源 SRC-ref:902；DOC_MINE ref902#51；CJK 1 220；2 blockquote 归一后逐字核过）。"
    "内容：Spinellis 记导入关系字段（文件↔贡献者、登录名↔全名邮箱）与 checkout 与原始数据相符之核验；"
    "立七字段（身份/层级/藏所/校验/工具/许可/关系）、必需与宜有分档、三处一致（树注/claim/全文库）、自反。"
    "台账：supplement/V07.tsv 1 行（ref902#51）；exceptions/V07.tsv 12.4.5→supplemented；fill_link 1 行。ch12 20/20 全部 filled。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 FAIL 1（U-17 他线 V57 件）、L19 19 363=19 363；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()