#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b098 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b098：3.3.2 报道口径与可核史实之间的出入填充"
content = (
    "008-7 第 98 批。3.3.2-报道口径与可核史实之间的出入 skeleton→filled（CL-4-274→SS-0001015；"
    "EV-DB-004044/004045，源 SRC-ref:810，block:28；DOC_MINE ref810#28；CJK 1 220；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记早期史书无一本完全准确、有的错得离谱，因 USENIX 讲史 incomplete 而请当事人合作；"
    "论三类出入（时间错乱/因果强加/人物错位）、成因（缺一手证词）、四步考订法、报道与评论之分、修正链、入本书的证据标准。"
    "台账：supplement/V07.tsv 1 行（ref810#28）；exceptions/V07.tsv 3.3.2→supplemented；fill_link 1 行（SS-0001015）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 19 条 PASS；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()