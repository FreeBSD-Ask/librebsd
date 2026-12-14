#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b087 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b087：12.4.1 填充（数字化项目的分布）"
content = (
    "008-7 第 87 批。12.4.1-数字化项目的分布 skeleton→filled（CL-4-263→SS-0001199；"
    "EV-DB-004022（block:1）／004023（block:41），源 SRC-ref:902；DOC_MINE ref902#1；CJK 1 285；2 blockquote 归一后逐字核过）。"
    "内容：Spinellis 记 Unix 史以 revision management repository 可得（1972 五千行至 2016 二千七百万行），并记 2e／2BSD／System III／Solaris／OpenBSD 等分支因散失、许可、工时而缺失；"
    "立五类主体分布（博物馆／社区档案／个人扫描／通用平台／学术项目）、择优三尺度（完整度／可核度／开放度）、时间维度与防中心化误判。"
    "台账：supplement/V07.tsv 1 行（ref902#1）；exceptions/V07.tsv 12.4.1→supplemented；fill_link 1 行；并回修 b085／b086 evidence anchor（470→50／14）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()