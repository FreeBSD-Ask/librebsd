#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b102：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-278'
EV1 = 'EV-DB-004052'
EV2 = 'EV-DB-004053'
TARGET = 'SS-0001019'
BATCH = '008-7-fill-v07c3-b102-20261213'

claim_text = (
    'Kernighan 记 UNIX 文档准备套件“has grown over the years”（数学、表格、图形排版），又记版式与文风由宏包（packages of formatting requests）定义；'
    '示文档集合之规模与分层及增补卷（Vol 2／2A）形制。'
)

ev1_quote = "The family of programs in the UNIX system's document preparation suite has grown over the years to encompass facilities for typesetting mathematics, tables, diagrams, and graphs on a vari"
ev1_fact = 'Kernighan 记文档准备套件逐年扩张（数学、表格、图形排版）。'

ev2_quote = 'In particular, page layout and document style are defined by packages of formatting requests. These are called “macro packages” because troff is a macro processor.'
ev2_fact = 'Kernighan 记版式与文风由宏包定义。'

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
            "values (?, 'SRC-ref:1646', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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