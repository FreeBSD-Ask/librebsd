#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b106：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-282'
EV1 = 'EV-DB-004060'
EV2 = 'EV-DB-004061'
TARGET = 'SS-0001023'
BATCH = '008-7-fill-v07c3-b106-20261213'

claim_text = (
    '1976 USG 版手册版本页记“Published by the UNIX Support Group January, 1976”（出版身份），应用说明页记“PROGRAM APPLICATION INSTRUCTION - 1 - PA-IC300-01 Section I Issue I, January 1976”（用途属性）；'
    '示“正式出版物”与“内部文档”之收档线：出版身份入正式库、用途属性入档案注，双线并收互见。'
)

ev1_quote = 'UNIX PROGRAMMER’S MANUAL Program Generic PG-iC300 issue 2 Published by the UNIX Support Group January, 1976'
ev1_fact = '1976 USG 版手册由 UNIX Support Group 发布（正式出版身份）。'

ev2_quote = 'PROGRAM APPLICATION INSTRUCTION - 1 - PA-IC300-01 Section I Issue I, January 1976'
ev2_fact = '同版手册应用说明页（内部用途属性）。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:0'), (EV2, ev2_quote, ev2_fact, 'block:0')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:11328', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
            [ev, anc, quote, fact],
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()