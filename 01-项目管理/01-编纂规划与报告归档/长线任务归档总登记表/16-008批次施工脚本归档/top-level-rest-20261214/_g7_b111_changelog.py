#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b111 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b111：4.2.4 一份刊物覆盖两域填充"
content = (
    "008-7 第 111 批。4.2.4-一份刊物覆盖两域 skeleton→filled（CL-4-287→SS-0001032；"
    "EV-DB-004070（block:0）／004071（block:1），源 SRC-ref:1648；DOC_MINE ref1648#0；CJK 1 200；2 blockquote 归一后逐字核过）。"
    "内容：BSTJ 刊名系统技术与 UNIX 商标；论两域同刊、域属、品牌统一、双层读者、方法论之示、对照之利、主次之辨、编排之合、融合时代。"
    "台账：supplement/V07.tsv 1 行（ref1648#0）；exceptions/V07.tsv 4.2.4→supplemented；fill_link 1 行（SS-0001032）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件复跑 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()