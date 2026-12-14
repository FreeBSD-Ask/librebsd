#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b105：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-281'
EV1 = 'EV-DB-004058'
EV2 = 'EV-DB-004059'
TARGET = 'SS-0001022'
BATCH = '008-7-fill-v07c3-b105-20261213'

claim_text = (
    '1976 USG 版《UNIX Programmer\'s Manual》版本页记“Program Generic PG-iC300 issue 2 Published by the UNIX Support Group January, 1976”，'
    '应用说明页记“PROGRAM APPLICATION INSTRUCTION - 1 - PA-IC300-01 Section I Issue I, January 1976”；示文档存件逐件可核之身份凭据。'
)

ev1_quote = 'UNIX PROGRAMMER’S MANUAL Program Generic PG-iC300 issue 2 Published by the UNIX Support Group January, 1976'
ev1_fact = '1976 USG 版手册版本页记编号、期次、机构与年月。'

ev2_quote = 'PROGRAM APPLICATION INSTRUCTION - 1 - PA-IC300-01 Section I Issue I, January 1976'
ev2_fact = '同版手册应用说明页记应用指令与期次。'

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