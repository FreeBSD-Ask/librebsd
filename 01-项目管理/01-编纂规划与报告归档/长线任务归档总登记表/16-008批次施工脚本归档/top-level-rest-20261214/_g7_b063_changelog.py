#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b063 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
# 取当前最大 id 与同日 entry_order
row = con.execute("select max(id) from entries").fetchone()
next_id = (row[0] or 0) + 1
row2 = con.execute("select max(entry_order) from entries where date='2026-12-11'").fetchone()
next_order = (row2[0] or 0) + 1

summary = "008-7 g7-b063：13.2.5 填充＋跨线 git 事故复原（10.2.2／13.1.5／13.2.1）"
content = (
    "008-7 第 63 批。①13.2.5-比较面的证据分级 skeleton→filled（CL-4-240→SS-0001213；"
    "EV-DB-003975/003976；DOC_MINE ref810#386；CJK 初 1 164 未达标，扩写 TOPS-10 分级示例至 1 270；2 blockquote）。"
    "②**跨线 git 事故修复（U-14）**：10.2.2（b015，CL-4-195→SS-0001150）被 4bbd1f432「On main: autostash」"
    "复置为 skeleton；13.1.5（b058，CL-4-235→SS-0001208）与 13.2.1（b059，CL-4-236→SS-0001209）"
    "被 fa55ab451（H 线 mail2d checkout）复置为 skeleton。两处 git 操作均非本组所为；三节 DB 行（fill_link／claim）完好，"
    "本组工作树内容未受损，g7-b063 一并 pathspec 提交复原（commit 345c443c5，7 文件，未裹挟他线）。"
    "③台账：supplement/V07.tsv 增 13.2.5 行；exceptions/V07.tsv 13.2.5→supplemented。"
    "④任务书 §五 增 b063 行、§六 增 U-14、§八 增变更记录。"
    "门禁（本组 V07 面）：43 件 V07 0 FAIL、39 件 V07 PASS（B3 FAIL 属 V69 他线不代改）、37 件 L1 19 363=19 363、"
    "24 件 0 直角引号、28／44 件 0、常备五项 PASS。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) "
    "values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-11', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()
