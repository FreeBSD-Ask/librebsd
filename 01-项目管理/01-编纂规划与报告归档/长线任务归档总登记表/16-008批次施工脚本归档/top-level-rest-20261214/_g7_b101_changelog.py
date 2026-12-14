#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b101 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b101：3.3.5 剪报与存档构成媒体面的底本填充（3.3 节完毕）"
content = (
    "008-7 第 101 批。3.3.5-剪报与存档构成媒体面的底本 skeleton→filled（CL-4-277→SS-0001018；"
    "EV-DB-004050/004051，源 SRC-ref:810，block:14；DOC_MINE ref810#14；CJK 1 201；2 blockquote 归一后逐字核过）。"
    "内容：Salus 书版权页记 AT&T 档案照片与 LC 编目；论剪报选择偏差、机构档案立场、数字化混编、双注体例、两次过滤、版权许可、不以剪报代舆论。"
    "台账：supplement/V07.tsv 1 行（ref810#14）；exceptions/V07.tsv 3.3.5→supplemented；fill_link 1 行（SS-0001018）。3.3 节 5/5 完毕。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()