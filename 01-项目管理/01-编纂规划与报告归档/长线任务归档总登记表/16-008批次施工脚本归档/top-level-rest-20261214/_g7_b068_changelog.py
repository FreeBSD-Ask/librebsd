#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b068 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b068：13.3.5 填充（方法局限的自反披露；13.3 全节 5/5）"
content = (
    "008-7 第 68 批。13.3.5-方法面的自反声明 skeleton→filled（CL-4-245→SS-0001218；"
    "EV-DB-003986/003987；DOC_MINE ref810#978；CJK 1 241；2 blockquote 逐字核过）。"
    "内容：Salus 结语以“态度”解释 Unix 之成、以“I believe”分开判断与事实，并把商业实体“未见”留作后来者之题；"
    "据此立自反声明三件（立场／限度／补救）、三种对象（材料／方法／立场）、可操作模板与两病（仪式化／自贬化），并立“声明本身可被复核”。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.3.5→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；"
    "37 件 L1 19 363=19 363；28／24／44 全 0。**13.3 节 5/5 填充完毕**（13.1／13.2／13.3 各 5/5）；第 13 章余 13.4（5 节 skeleton）。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()