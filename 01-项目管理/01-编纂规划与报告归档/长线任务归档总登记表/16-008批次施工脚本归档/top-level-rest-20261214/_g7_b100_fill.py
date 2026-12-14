#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b100：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-276'
EV1 = 'EV-DB-004048'
EV2 = 'EV-DB-004049'
TARGET = 'SS-0001017'
BATCH = '008-7-fill-v07c3-b100-20261213'

claim_text = (
    'Salus 记“the Unix eruption in publishing came in 1984—the lava flow has not yet abated”，并记英国首批 UNIX 书；'
    '示媒体报道与出版成规模滞后约十年（技术扩散早、新闻与商业后至）。'
)

ev1_quote = 'But the Unix eruption in publishing came in 1984—the lava flow has not yet abated.'
ev1_fact = 'Salus 记 UNIX 出版喷发于 1984 年。'

ev2_quote = "The first volumes were also appearing in Britain: Chris Miller and Roger Boyle's Unix for Users (Blackwell), A.N. Walker's The UNIX Environment (Wiley) and P.J. Brown's truly excellent Starting with UNIX (Addison-Wesley) were the starters."
ev2_fact = 'Salus 记英国首批 UNIX 书。'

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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()