#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b097 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b097：3.2.5 会议录与期刊本的先后填充"
content = (
    "008-7 第 97 批。3.2.5-会议录与期刊本的先后 skeleton→filled（CL-4-273→SS-0001013；"
    "EV-DB-004042/004043，源 SRC-ref:810，block:270；DOC_MINE ref810#270；CJK 1 207；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记论文交付会议后六个月内安装数成三倍、修订版刊 1974-07 CACM 时编辑称 elegant；论会版及时与刊版权威、差异考订、版本标识、读者面、非先劣后优。"
    "台账：supplement/V07.tsv 1 行（ref810#270）；exceptions/V07.tsv 3.2.5→supplemented；fill_link 1 行（SS-0001013）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()