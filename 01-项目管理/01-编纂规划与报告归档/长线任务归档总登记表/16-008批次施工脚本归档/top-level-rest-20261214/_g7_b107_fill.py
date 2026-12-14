#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b107：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-283'
EV1 = 'EV-DB-004062'
EV2 = 'EV-DB-004063'
TARGET = 'SS-0001028'
BATCH = '008-7-fill-v07c4-b107-20261213'

claim_text = (
    'BSTJ 1978 专刊记 Johnson 与 Ritchie 论文（收稿 1977-12-05）及其可移植性立场“essentially all programs should be written in a language well above the level of machine instructions”；'
    '示 CACM 1974 首论（宣告）与 BSTJ 1978 专刊（经验）之互补，期刊与会议文献各管一段。'
)

ev1_quote = 'UNIX Time-Sharing System: Portability of C Programs and the UNIX System By S. C. JOHNSON and D. M. RITCHIE (Manuscript received December 5, 1977)'
ev1_fact = 'BSTJ 1978 专刊记 Johnson 与 Ritchie 论文及收稿日。'

ev2_quote = 'Thus, we take the position that essentially all programs should be written in a language well above the level of machine instructions.'
ev2_fact = 'BSTJ 记可移植性立场：程序应写于高层语言。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:0'), (EV2, ev2_quote, ev2_fact, 'block:3')]:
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()