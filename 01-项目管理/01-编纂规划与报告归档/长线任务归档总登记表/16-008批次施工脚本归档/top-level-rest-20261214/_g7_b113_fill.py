#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b113：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-289'
EV1 = 'EV-DB-004074'
EV2 = 'EV-DB-004075'
TARGET = 'SS-0001024'
BATCH = '008-7-fill-v07c4-b113-20261213'

claim_text = (
    'Salus 记 CACM 编辑部评 Thompson 与 Ritchie 之文为“elegant”，又记论文交付后六个月内安装数成三倍；'
    '示 CACM 之“会刊”性格——以可读的学术服务全体会员，处通俗与学术之间。'
)

ev1_quote = 'the CACM editorial referred to Thompson and Ritchie\'s work as “elegant.”'
ev1_fact = 'Salus 记 CACM 编辑评其文为 elegant。'

ev2_quote = 'Within six months of its delivery, the number of installations had trebled.'
ev2_fact = 'Salus 记论文交付后六个月内安装数成三倍。'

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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()