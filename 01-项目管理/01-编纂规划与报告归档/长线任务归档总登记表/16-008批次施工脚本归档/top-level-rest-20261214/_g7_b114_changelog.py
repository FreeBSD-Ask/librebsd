#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b114 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-13'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b114：4.1.2 填充（UNIX 论文的刊发脉络）"
content = (
    "008-7 第 114 批。4.1.2 UNIX 论文的刊发脉络 skeleton→filled（CL-4-290→SS-0001025；"
    "EV-DB-004076/004077，源 SRC-ref:810，block:266；DOC_MINE ref810#266；CJK 1 264；2 blockquote 逐字核过）。"
    "内容：Salus 记 1973-02 第三版手册出版、系统装 16 站点（皆在 AT&T／西电内）、"
    "Thompson 与 Ritchie（得 Morris／McIlroy／Ossanna constant support）向 ACM SOSP 投摘要（1973-10 IBM Watson 中心）；"
    "立“手册—会议—期刊”三环次序、公开之阶／修订之链／影响之积三层意义、署名与致谢之分、载体之序与修订难易，"
    "并辨“小会”之相对规模与人数记载互歧（not a very large meeting vs several hundred），与 3.2.5 分工（两世之别／三环之序）。"
    "坑：原文 Mcllroy 为 McIlroy 之 OCR 误识，blockquote 照录并注“原文 OCR 形”。"
    "台账：supplement/V07.tsv 1 行（ref810#266）；exceptions/V07.tsv 4.1.2→supplemented/doc_mine；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；44 件 0；28 件 V07 0；24 件 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-13', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()