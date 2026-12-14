#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b067：13.3.4 填充落库"""
import duckdb

CLAIM = 'CL-4-244'
EV1 = 'EV-DB-003984'
EV2 = 'EV-DB-003985'
TARGET = 'SS-0001217'
BATCH = '008-7-fill-v07c13-b067-20261212'

claim_text = (
    '反例按三级处置：遗漏者补、失准者校、大错者溯；处置前须先做同题检验，'
    '处置后须回写主说适用边界；Salus 前言评既往前史“全不完全准确、部分大错、Greg Rose 亦不完备”为三级样本。'
)

ev1_quote = (
    'By 1992, I had read about two dozen of these. None was completely accurate. '
    'Some were hilariously in error.'
)
ev1_fact = 'Salus 评既往前史：全不完全准确，部分大错。'

ev2_quote = (
    'At the January 1993 USENIX Association conference in San Diego, Greg Rose gave '
    'an excellent one-hour talk on history. But it, too, was incomplete.'
)
ev2_fact = 'Salus 评 Greg Rose 演讲：极佳但不完备。'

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
            "values (?, 'SRC-ref:810', 'block:28', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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