#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b075：12.1.2 填充（Toomey 第一版 Unix 复原方法；ch12 首条）"
content = (
    "008-7 第 75 批。12.1.2-源码重建的方法记述 skeleton→filled（CL-4-251→SS-0001185；"
    "EV-DB-003998/003999，源 SRC-ref:1636 Toomey 2010；DOC_MINE ref1636#20；CJK 1 213；2 blockquote 逐字核过）。"
    "内容：Toomey 记第一版 Unix 复原的务实取向与三原则（修错留痕、补件分列〔启动序列／init／SIMH 支持／文件系统工具〕、"
    "原件清单逐字转机读且改动与原清单分列）；方法记述可列四栏（原件／补件／改动／工具），属可复核性声明而非正确性担保。"
    "台账：supplement/V07.tsv 1 行（ref1636，非 810）；exceptions/V07.tsv 12.1.2→supplemented；fill_link 1 行。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 0 FAIL；39 件 FAIL 0；37 件 L1 19 363=19 363；"
    "44 件 0；24／28 本组面 0（V68 他线 FAIL，不代改）。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()