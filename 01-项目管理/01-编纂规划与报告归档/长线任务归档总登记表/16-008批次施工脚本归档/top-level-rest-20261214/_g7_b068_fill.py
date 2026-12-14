#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b068：13.3.5 填充落库"""
import duckdb

CLAIM = 'CL-4-245'
EV1 = 'EV-DB-003986'
EV2 = 'EV-DB-003987'
TARGET = 'SS-0001218'
BATCH = '008-7-fill-v07c13-b068-20261212'

claim_text = (
    '方法局限以自反声明披露：立场（我在何处说话）、限度（方法做不到什么）、补救（后来者可怎样补）三件齐备；'
    'Salus 结语以“I believe”分开判断与事实，示自报判断、留题补完两法；声明须精确（可答最薄章／最弱结论／单一来源处），且本身可被复核。'
)

ev1_quote = (
    'Perhaps foremost among these was the attitude that prevailed at Bell Labs. '
    "Dennis Ritchie's words about fun and utility in Chapter 1 exemplify this attitude."
)
ev1_fact = 'Salus 结语以“态度”解释 Unix 之成，示自反声明的立场一栏。'

ev2_quote = (
    'From CTSS to Multics to Unix on the PDP-11/20 to where we are now has been a long '
    'tale—a 30-year story. But there are lessons to be learned that I believe many (if not '
    'all) of the commercial entities of the computer industry have not seen.'
)
ev2_fact = 'Salus 以“I believe”分之判断与事实，并把商业实体“未见”留作后来者之题。'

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
            "values (?, 'SRC-ref:810', 'block:978', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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