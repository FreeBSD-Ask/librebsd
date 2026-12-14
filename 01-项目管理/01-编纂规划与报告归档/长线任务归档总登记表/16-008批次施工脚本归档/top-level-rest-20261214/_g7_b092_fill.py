#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-268'
EV1 = 'EV-DB-004032'
EV2 = 'EV-DB-004033'
TARGET = 'SS-0000981'
BATCH = '008-7-fill-v07c12-b092-20261212'

claim_text = (
    'Johnson 与 Ritchie 记程序可移植判准（moved to new computing environments with much less effort than rewrite）与语言跨机器之限'
    '（few computer languages ... a handful of kinds of machines）；二者可为 Bourne 书例证取跨机器共同面之技术底。'
)

ev1_quote = 'Computer programs are portable to the extent that they can be moved to new computing environments with much less effort than it would take to rewrite them.'
ev1_fact = 'Johnson 与 Ritchie 记程序可移植之判准。'

ev2_quote = 'few computer languages are understood by more than a handful of kinds of machines, and those that are (for example, Fortran and Cobol) tend to be rather limited in their scope'
ev2_fact = 'Johnson 与 Ritchie 记语言跨机器之限。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:0'), (EV2, ev2_quote, ev2_fact, 'block:1')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:1648', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-12 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()