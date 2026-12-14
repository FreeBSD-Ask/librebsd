#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b070 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b070：13.4.2 填充（Our Founders 牌校正归属与辨虚构）"
content = (
    "008-7 第 70 批。13.4.2-异系材料的取舍原则 skeleton→filled（CL-4-247→SS-0001220；"
    "EV-DB-003990/003991；DOC_MINE ref810#72；CJK 1 239；2 blockquote 逐字核过）。"
    "内容：Salus 引 1987 年 Tilson“Our Founders”纪念牌，校正归属（Thompson 发起、Ritchie 与 Canaday 紧随、BTL 小组共成），"
    "并辨开场故事“是虚构却离事实不远”；据此立异系材料取舍五原则（校正归属／区分大体与精确／区分虚构与事实／以论题定取舍／留取舍之痕）＋三类分立＋限度存疑。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.4.2→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；"
    "37 件 L1 19 363=19 363；28／24／44 全 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()