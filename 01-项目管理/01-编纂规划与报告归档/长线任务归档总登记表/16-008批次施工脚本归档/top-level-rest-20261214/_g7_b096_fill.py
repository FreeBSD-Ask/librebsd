#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b096：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-272'
EV1 = 'EV-DB-004040'
EV2 = 'EV-DB-004041'
TARGET = 'SS-0001012'
BATCH = '008-7-fill-v07c3-b096-20261212'

claim_text = (
    'Salus 记格拉斯哥研讨会 1977-05-27 约 40 人与会，又记英国用户组通讯由 DECUS UK 付复印与邮资；'
    '示早期文集之会员限定、印数有限与机构补贴发行机制。'
)

ev1_quote = 'There was, indeed, a colloquium in Glasgow on 27 May 1977, “attended by about 40 people.”'
ev1_fact = 'Salus 记格拉斯哥研讨会约 40 人与会。'

ev2_quote = 'DECUS UK paid for duplication and postage.'
ev2_fact = 'Salus 记 DECUS UK 支付复印与邮资。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:330'), (EV2, ev2_quote, ev2_fact, 'block:330')]:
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