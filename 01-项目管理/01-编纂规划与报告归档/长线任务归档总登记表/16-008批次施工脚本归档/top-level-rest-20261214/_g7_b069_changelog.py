#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b069 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b069：13.4.1 填充（Multics 文书丰与 TSS／TOPS 稀薄）"
content = (
    "008-7 第 69 批。13.4.1-边界判定的文献凭据 skeleton→filled（CL-4-246→SS-0001219；"
    "EV-DB-003988/003989；DOC_MINE ref810#162；CJK 1 246；2 blockquote 逐字核过）。"
    "内容：比较边界由文献可得性划定，Multics 侧文书丰（3 000 页 SPM 经评审、Van Vleck 回忆、在运清单、影响名单）"
    "而 TSS／TOPS 稀薄；立富侧偏重／稀侧沉默／边界漂移三后果与列系／列凭／定档三步，沿后代反推补稀薄侧，"
    "边界判定须带日期与凭据标准。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.4.1→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；"
    "37 件 L1 19 363=19 363；28／24／44 全 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()