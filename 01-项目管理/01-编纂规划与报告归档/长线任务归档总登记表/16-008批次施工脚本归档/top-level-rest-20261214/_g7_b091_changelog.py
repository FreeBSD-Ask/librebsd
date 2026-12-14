#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b091 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b091：2.1.4 铅印与胶片两形发行填充（记 U-18 SS 号错位）"
content = (
    "008-7 第 91 批。2.1.4-铅印与胶片两形发行 skeleton→filled（CL-4-267→SS-0000977；"
    "EV-DB-004030/004031，源 SRC-ref:1527，block:12307；DOC_MINE ref1527#12307；CJK 1 282；2 blockquote 归一后逐字核过）。"
    "内容：V7 版本页记版次卷次年月机构、前言记署名之变；论铅印本之定、署名三层（署名者／协作群／机构）、胶片与影印形制（一手待补标存疑）、版本链基准、三种引用体例、形制非正副。"
    "事故与修复：初误用 SS-0001204（实为 13.1.1）撞既有 fill_link 失败，已清 CL-4-267／EV-DB-004030／004031 残留并按 targets.tsv 的 section 列取正确 target 重落；记 U-18。"
    "台账：supplement/V07.tsv 1 行（ref1527#12307）；exceptions/V07.tsv 2.1.4→supplemented；fill_link 1 行（SS-0000977）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()