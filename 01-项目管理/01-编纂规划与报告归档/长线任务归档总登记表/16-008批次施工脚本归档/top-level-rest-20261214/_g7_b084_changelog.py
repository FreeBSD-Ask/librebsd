#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b084 changelog 写入（一次性脚本，script/ 不入库）"""
import duckdb

con = duckdb.connect('01-项目管理/00-变更记录/changelog.duckdb')
next_id = (con.execute("select max(id) from entries").fetchone()[0] or 0) + 1
next_order = (con.execute("select max(entry_order) from entries where date='2026-12-12'").fetchone()[0] or 0) + 1
summary = "008-7 g7-b084：12.3.2 填充（基础设施史的进路）"
content = (
    "008-7 第 84 批。12.3.3-平台史的比较视野 skeleton→filled（CL-4-260→SS-0001196；"
    "EV-DB-004016/004017，源 SRC-ref:810；DOC_MINE ref810#50；CJK 1 250；2 blockquote 归一后逐字核过）。"
    "内容：Salus 记 Unix 可移植、机器无关、非厂商为卖硬件而作；立平台史比较维度（用户／开发者／硬件多边性、标准开放度、生命周期、网络效应之规模与锁定），"
    "声明维度与权重、跨时段比较，并防胜者史观。"
    "台账：supplement/V07.tsv 1 行（ref810#50）；exceptions/V07.tsv 12.3.3→supplemented；fill_link 1 行。"
    "门禁遗留三修：①补 68 个 filled 节尾空行，D2 块形（须恰 5 行）全清（b063—b083 通病）；"
    "②D3 evidence 源占位 SRC-ref:902 改正（b082→1636、b083→810，共 4 行；b084 落库即 810）；"
    "③b016 遗留 3.1.1／3.1.2／3.1.5 共 4 块抬头 官方文档→学术记载（按 raw_source.source_type=academic_work 表定）。"
    "门禁：claim 库 guard PASS 前后；审计库 guard-path PASS；43 件 V07 终报 0 FAIL（余 587 FAIL 均他线）；39 件 FAIL 0；37 件 L1 19 363=19 363；24 件 PASS；44 件 0；28 件 V07 0。"
)
con.execute(
    "insert into entries (id, date, entry_order, summary, content, created_at) values (?, ?, ?, ?, ?, now())",
    [next_id, '2026-12-12', next_order, summary, content],
)
print(f"inserted id={next_id} order={next_order}")
con.close()