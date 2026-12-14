#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b065 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-11'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b065：13.3.2 填充（OS 两式定义与功能类比，可比性判准）"
content = (
    "008-7 第 65 批。13.3.2-可比性的判准设定 skeleton→filled（CL-4-242→SS-0001215；"
    "EV-DB-003980/003981；DOC_MINE ref810#134；CJK 1 251；2 blockquote 逐字核过，OCR 软连符 ¬ 已按先例清洗）。"
    "内容：Salus 引 Spafford“便利抽象”与 Enslow“受控共享机制”两式 OS 定义（示对象定义即比较轴之选），"
    "并以“政府”类比立功能判准；由此提出四层判准（对象定义／功能类比／年代窗口／计量口径）与“可比性声明”。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.3.2→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 V07 PASS；"
    "37 件 L1 19 363=19 363；28／24／44 全 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-11', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()