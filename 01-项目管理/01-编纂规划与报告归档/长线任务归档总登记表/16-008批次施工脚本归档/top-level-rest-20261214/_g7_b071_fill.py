#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b071：13.4.3 填充落库"""
import duckdb

CLAIM = 'CL-4-248'
EV1 = 'EV-DB-003992'
EV2 = 'EV-DB-003993'
TARGET = 'SS-0001221'
BATCH = '008-7-fill-v07c13-b071-20261212'

claim_text = (
    '他系引用须注层级：系、人、引/述、事/判四栏；Salus 对“told to Mahoney”口述引文给出完整出处'
    '（编辑、转写、出版方、年份、场合），并明引 Unix 手册与他系比较；防层级滑动与系际混淆，'
    '判断自报为判断、事实给凭据，限定句法标出所据之系。'
)

ev1_quote = (
    'The citations noted as "told to Mahoney" are from AT&T Bell Laboratories, '
    '"The Unix Oral History Project: Release.O, The Beginning," ed. and transcr. by Michael S. '
    'Mahoney (Typescript distributed by AT&T at UNIX Expo, 1989).'
)
ev1_fact = 'Salus 给“told to Mahoney”口述引文完整出处。'

ev2_quote = (
    'Many today find the man pages too terse and uninformative, but whatever the complaints, '
    'they are infinitely better than the information available with other operating systems.'
)
ev2_fact = 'Salus 明引 Unix 手册与他系比较。'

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
            "values (?, 'SRC-ref:810', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
            [ev, 'block:36' if ev==EV1 else 'block:206', quote, fact],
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