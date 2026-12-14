#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b099 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b099：3.3.3 访谈与厂商材料两处来源填充"
content = (
    "008-7 第 99 批。3.3.3-访谈与厂商材料两处来源 skeleton→filled（CL-4-275→SS-0001016；"
    "EV-DB-004046/004047，源 SRC-ref:810，block:1004；DOC_MINE ref810#1004；CJK 1 216；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记商业出版始自 Gautier 1981 书、AT&T Martin 称约十万套 UNIX 运行；论访谈之记忆偏差、厂商材料之宣传偏差、三步考订、并重互校、记录方式与归档之难。"
    "台账：supplement/V07.tsv 1 行（ref810#1004）；exceptions/V07.tsv 3.3.3→supplemented；fill_link 1 行（SS-0001016）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()