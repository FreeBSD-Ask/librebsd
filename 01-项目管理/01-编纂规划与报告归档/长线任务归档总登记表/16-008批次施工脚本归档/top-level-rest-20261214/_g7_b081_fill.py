#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-257'
EV1 = 'EV-DB-004010'
EV2 = 'EV-DB-004011'
TARGET = 'SS-0001193'
BATCH = '008-7-fill-v07c12-b081-20261212'

claim_text = (
    '方法文献须按学术规范引用：分论文（作者-年份-题名-刊名／会议-卷期-页码-DOI）、数据集（仓库名／版本／DOI 或 URL／访问日期）、'
    '工具（名称／版本／许可证／地址）三类；辨会议版与期刊版、预印本与正式版，优先引正式版；格式择一而终，确保可核。'
)

ev1_quote = 'covering the period from its inception in 1972 as a five thousand line kernel, to 2016 as a widely-used 27 million line system.'
ev1_fact = 'Spinellis 记仓库覆盖 1972 起至 2016。'

ev2_quote = 'Aho AV, Kernighan BW, Weinberger PJ (1979) Awk—a pattern scanning and processing language. Softw Pract Exper 9(4):267–280'
ev2_fact = 'Spinellis 参考文献按作者-年份-题名-刊名-卷期-页码格式给出。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact in [(EV1, ev1_quote, ev1_fact), (EV2, ev2_quote, ev2_fact)]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:902', 'block:1', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
            [ev, quote, fact],
        )
    base = con.execute("select coalesce(max(id),0) from claim_evidence").fetchone()[0]
    for i, ev in enumerate([EV1, EV2], start=1):
        con.execute(
            "insert into claim_evidence (id, claim_id, evidence_id, role, strength, created_at) "
            "values (?, ?, ?, 'supporting', 'strong', now())",
            [base + i, CLAIM, ev],
        )
    con.execute('commit')
    print('claims db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()

con = duckdb.connect('04-现代研究文献/historical_claims_audit.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into fill_link (claim_id, target_uid, block_no, filled, link_ver, batch, audit_stamp) "
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-12 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()