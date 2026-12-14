#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b074 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b074：V07 第 12 章改题落账（20 题 tv=2，重签 title.ok）"
content = (
    "008-7 第 74 批。V07 第 12 章改题：T317 五候选（20 节×5，100 行写组库 title_candidate，batch 008-7-t317-v07c12-20261212）；"
    "T121 置空＋T311 落账＋T311b 同步（V07.tsv 20 行 title→选中题、title_version=2、status=final；target_identity/target_set 同步 20/20）；"
    "V07.title.ok 重签（ledger_sha256=d22d2126…，approved_at 2026-12-12）。"
    "39 件首轮 C8b 2 簇超限（“文献”×4、“限度”×4），换 12.3.1→“纲领文本”、12.2.3→“解读尺度”后 FAIL 0；38 件 3/3；41 件仅披露 V58／V71 他线；"
    "写前写后 guard-path PASS。ch12 进入填充队列（16 skeleton／4 filled）。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()