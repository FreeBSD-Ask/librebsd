#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-264'
EV1 = 'EV-DB-004024'
EV2 = 'EV-DB-004025'
TARGET = 'SS-0001200'
BATCH = '008-7-fill-v07c12-b088-20261212'

claim_text = (
    'Toomey 记第一版复原 OCR 工序（约十人扫描、识别、目视校错）与 machine-readable and verified 之后寻汇编器；'
    '示数字化层级之跃迁（影像→OCR→校对→源码）及各层错误源。'
)

ev1_quote = 'Initially, a team of approximately 10 people undertook the task of scanning the paper document with OCR software to convert it into machine-readable format, including the arduous task of visually inspecting the output to correct mistakes.'
ev1_fact = 'Toomey 记 OCR 工序须目视校错。'

ev2_quote = 'With the kernel’s source code in machine-readable form and verified, the search for an assembler began.'
ev2_fact = 'Toomey 记源码机器可读且核验后方寻汇编器。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:15'), (EV2, ev2_quote, ev2_fact, 'block:16')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:1636', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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