#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b097：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-273'
EV1 = 'EV-DB-004042'
EV2 = 'EV-DB-004043'
TARGET = 'SS-0001013'
BATCH = '008-7-fill-v07c3-b097-20261212'

claim_text = (
    'Salus 记 Thompson 论文交付会议后六个月内安装数成三倍，又记修订版刊于 1974 年 7 月 Communications of the ACM 时编辑称其 work as elegant；'
    '示同一论文会议版之及时与期刊版之权威，及其先后与考订。'
)

ev1_quote = 'Within six months of its delivery, the number of installations had trebled.'
ev1_fact = 'Salus 记论文交付会议后六个月内安装数成三倍。'

ev2_quote = "the CACM editorial referred to Thompson and Ritchie's work as “ele”."
ev2_fact = 'Salus 记修订版刊 CACM 时编辑称其 work as elegant。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:270'), (EV2, ev2_quote, ev2_fact, 'block:270')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:810', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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