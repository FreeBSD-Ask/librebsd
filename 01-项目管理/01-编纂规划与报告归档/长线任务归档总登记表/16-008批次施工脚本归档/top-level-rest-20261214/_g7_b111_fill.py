#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b111：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-287'
EV1 = 'EV-DB-004070'
EV2 = 'EV-DB-004071'
TARGET = 'SS-0001032'
BATCH = '008-7-fill-v07c4-b111-20261213'

claim_text = (
    'BSTJ 刊名“THE BELL SYSTEM TECHNICAL JOURNAL Vol. 57, No. 6”以“系统技术”为总名，UNIX 论文注“UNIX is a trademark of Bell Laboratories”；'
    '示一份刊物覆盖通信与计算两域、贝尔品牌统摄两域。'
)

ev1_quote = 'THE BELL SYSTEM TECHNICAL JOURNAL Vol. 57, No. 6'
ev1_fact = 'BSTJ 刊名以系统技术为总名。'

ev2_quote = 'UNIX is a trademark of Bell Laboratories.'
ev2_fact = 'UNIX 为贝尔实验室商标（品牌统摄两域）。'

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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()