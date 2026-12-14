#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b066 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b066：13.3.3 填充（单位与口径先行选定）＋13.3.1 H1 复原"
content = (
    "008-7 第 66 批。①13.3.3-单位与口径的选定 skeleton→filled（CL-4-243→SS-0001216；"
    "EV-DB-003982/003983，anchor block:648；DOC_MINE ref810#648；CJK 1 246；2 blockquote 逐字核过）。"
    "内容：Salus 记 Kashtan 的 Unix／VMS 性能比较与 Hawthorn“双方各有测量”、Ubell 记 Bill Joy 以指令数优化，"
    "示系统单位（内核／发行／实例）、指标单位（吞吐／延迟／指令数）、时段单位（年／版本／事件）与证据单位须先选定后比较。"
    "②**并修 b064 遗留**：13.3.1 H1 被他线工作树写改为 title-design 新题（引入方法的文献线索），与 outline／fragments／design 台账旧题不一致，"
    "本批复原为操作题（方法论引入的文献线索），并记任务书 U-15（V07 第 10／11／13 章共 60 小节 title-design 新题未落 outline，属落账缺口）。"
    "台账：supplement/V07.tsv 1 行；exceptions/V07.tsv 13.3.3→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；28／24／44 全 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()