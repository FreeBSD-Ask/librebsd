#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b071 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b071：13.4.3 填充（他系引用的层级规范）"
content = (
    "008-7 第 71 批。13.4.3-引用他系材料的规范 skeleton→filled（CL-4-248→SS-0001221；"
    "EV-DB-003992/003993；DOC_MINE ref810#36；CJK 1 225；2 blockquote 逐字核过，OCR 字 O 按 DB 逐字保真）。"
    "内容：他系引用四栏（系、人、引/述、事/判）；Salus 给“told to Mahoney”口述引文完整出处（编辑、转写、出版方、年份、场合），"
    "并明引 Unix 手册与他系比较；防层级滑动与系际混淆，判断自报为判断、事实给凭据，限定句法标出所据之系。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.4.3→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；"
    "37 件 L1 19 363=19 363；28／24／44 全 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()