#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b099：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-275'
EV1 = 'EV-DB-004046'
EV2 = 'EV-DB-004047'
TARGET = 'SS-0001016'
BATCH = '008-7-fill-v07c3-b099-20261212'

claim_text = (
    'Salus 记商业出版始自 1981 年 Gautier《Using the Unix System》（基于 V7），又记 AT&T 副总裁 Martin 在序言称“there are on the order of 100,000 UNIX systems now in operation”；'
    '示当事人访谈与厂商材料两处来源之性质、偏差与考订。'
)

ev1_quote = "Commercial Unix publishing began with Richard L. Gautier's truly inadequate Using the Unix System (Reston Publishing Company, 1981), which was based on Version 7."
ev1_fact = 'Salus 记商业出版始自 Gautier 1981 年书。'

ev2_quote = 'Robert L. Martin (then Executive Director of the Computer Systems Software division) in the “Preface” that “there are on the order of 100,000 UNIX systems now in operation” is the key'
ev2_fact = 'Salus 记 AT&T 副总裁 Martin 称约十万套 UNIX 在运行。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:1004'), (EV2, ev2_quote, ev2_fact, 'block:1004')]:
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