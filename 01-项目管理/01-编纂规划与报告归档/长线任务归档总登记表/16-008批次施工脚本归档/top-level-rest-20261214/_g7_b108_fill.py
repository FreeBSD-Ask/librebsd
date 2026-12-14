#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b108：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-284'
EV1 = 'EV-DB-004064'
EV2 = 'EV-DB-004065'
TARGET = 'SS-0001029'
BATCH = '008-7-fill-v07c4-b108-20261213'

claim_text = (
    'BSTJ 版权页记“Copyright © 1978 American Telephone and Telegraph Company ... Vol. 57, No. 6”（机构刊物），又记 UNIX（原文标 UNIX*）移植至 Interdata 8/32、源码表示在各环境相同；'
    '示贝尔系统自办机构刊物之实与 UNIX 1978 专刊的工程经验。'
)

ev1_quote = 'Copyright © 1978 American Telephone and Telegraph Company THE BELL SYSTEM TECHNICAL JOURNAL Vol. 57, No. 6'
ev1_fact = 'BSTJ 版权页记出版者 AT&T 与卷期（机构刊物）。'

ev2_quote = 'operating system and most of its software have been transported to the interdata 8132. The source-language representation of most of the code involved is identical in all environments.'
ev2_fact = 'BSTJ 记 UNIX 移植至 Interdata 8/32 的结果。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:0'), (EV2, ev2_quote, ev2_fact, 'block:0')]:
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