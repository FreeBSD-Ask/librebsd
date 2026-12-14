#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b079 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b079：12.2.3 填充（计量结论的解读分寸）"
content = (
    "008-7 第 79 批。12.2.3-计量结论的解读分寸 skeleton→filled（CL-4-255→SS-0001191；"
    "EV-DB-004006/004007，源 SRC-ref:902；DOC_MINE ref902#41；CJK 1 236；2 blockquote 归一后逐字核过）。"
    "内容：Spinellis 明列数据集局限（2BSD／System III／Solaris／OpenBSD 支线缺失、多人作品仅记首位作者、同人多名、"
    "git blame 止于 CVS→SVN 转换点）；立四道分寸（缺档／归属／同人多名／转换断点）与限定语、区间代点估计、描述档与解释档之分。"
    "台账：supplement/V07.tsv 1 行（ref902#41）；exceptions/V07.tsv 12.2.3→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()