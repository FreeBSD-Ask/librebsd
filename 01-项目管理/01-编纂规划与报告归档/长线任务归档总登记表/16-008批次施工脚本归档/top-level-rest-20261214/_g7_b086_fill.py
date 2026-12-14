#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-262'
EV1 = 'EV-DB-004020'
EV2 = 'EV-DB-004021'
TARGET = 'SS-0001198'
BATCH = '008-7-fill-v07c12-b086-20261212'

claim_text = (
    'Toomey 记复原第一版 Unix 所面对的三问（环境不全可否补缺、软件完好可否用非同时代工具重建可执行体），'
    '可移作书目辑录的取舍标准（补缺类／非同时工具类）。'
)

ev1_quote = 'Similarly, if the environment is incomplete, is it acceptable to rebuild the missing pieces?'
ev1_fact = 'Toomey 记复原须问环境不全时可否重建缺失部分。'

ev2_quote = 'Even if the software is intact, is it acceptable to use non-contemporaneous tools such as a modern assembler or cross-compiler to reconstruct the executable from the historical source code?'
ev2_fact = 'Toomey 记复原须问软件完好时可否用非同时代工具重建。'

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
            "values (?, 'SRC-ref:1636', 'block:470', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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