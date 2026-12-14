#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b104 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b104：3.4.3 写作规范见于文本样本填充"
content = (
    "008-7 第 104 批。3.4.3-写作规范见于文本样本 skeleton→filled（CL-4-280→SS-0001021；"
    "EV-DB-004056（block:2）／004057（block:25），源 SRC-ref:1646；DOC_MINE ref1646#2；CJK 1 220；2 blockquote 归一后逐字核过）。"
    "内容：Kernighan 记增补卷示味写法与 troff 多帧电影样本；论手册页样本、工具示味、动态演示、自反、样本选择与可复现、与 3.4.2 分工、非唯一规范。"
    "台账：supplement/V07.tsv 1 行（ref1646#2）；exceptions/V07.tsv 3.4.3→supplemented；fill_link 1 行（SS-0001021）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()