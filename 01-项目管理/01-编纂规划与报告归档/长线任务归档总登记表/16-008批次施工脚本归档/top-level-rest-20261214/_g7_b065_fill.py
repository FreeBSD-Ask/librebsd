#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b065：13.3.2 填充落库"""
import duckdb

CLAIM = 'CL-4-242'
EV1 = 'EV-DB-003980'
EV2 = 'EV-DB-003981'
TARGET = 'SS-0001215'
BATCH = '008-7-fill-v07c13-b065-20261211'

claim_text = (
    '可比性须先设判准、后行比较：Salus 引 Spafford 与 Enslow 两式操作系统定义（便利抽象／受控共享机制），'
    '示对象定义即比较轴之选；又立功能类比与年代窗口两层；判准未定即开比，所得只是并置而非比较。'
)

ev1_quote = (
    'Gene Spafford of Purdue University remarked to me that an operating system "is there to '
    'provide more convenient abstractions. One of my former professors, Phil Enslow, used to '
    'define an OS as the mechanisms, policies, and procedures that supported the controlled '
    'sharing of computing resources."'
)
ev1_fact = 'Salus 引 Spafford 与 Enslow 两式操作系统定义，示对象定义即比较判准。'

ev2_quote = (
    'The OS offers convenience to the user and efficiency where the hardware is concerned. '
    'It has been compared to a government in that while it serves no useful function itself, '
    'it supplies the environment in which other programs can function.'
)
ev2_fact = 'Salus 以“政府”类比操作系统，给出功能判准。'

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
            "values (?, 'SRC-ref:810', 'block:134', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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
    print('claims db OK: claim=1 evidence=2 claim_evidence=2')
except Exception:
    con.execute('rollback')
    raise
finally:
    con.close()

con = duckdb.connect('04-现代研究文献/historical_claims_audit.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into fill_link (claim_id, target_uid, block_no, filled, link_ver, batch, audit_stamp) "
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-11 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK: fill_link=1')
except Exception:
    con.execute('rollback')
    raise
finally:
    con.close()