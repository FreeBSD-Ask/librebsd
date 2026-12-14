#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b073 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b073：13.4.5 填充（逐节核查五关与三果；第 13 章 20/20 完毕）"
content = (
    "008-7 第 73 批。13.4.5-边界面的逐节核查 skeleton→filled（CL-4-250→SS-0001223；"
    "EV-DB-003996/003997；DOC_MINE ref810#80；CJK 1 202；2 blockquote 逐字核过，¬ 软连符清洗、尾点按 DB 逐字保真）。"
    "内容：逐节核查五关（归属／证据可溯／他系标清／争议登记／与别节冲突）与三果（确认／补正／开放）、核查记录留账；"
    "Salus 记文件系统工作文档抄录成文与“UNICS”改“UNIX”归属不可考（多人皆言、Kernighan 亦不复记），示核查可把“据说”逼成“可核”，不可考亦诚实；核查管记录可信、证据复核管史实可靠。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.4.5→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；28／24／44 全 0。"
    "**第 13 章 20/20 全部填充完毕**（13.1／13.2／13.3／13.4 各 5/5）。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()