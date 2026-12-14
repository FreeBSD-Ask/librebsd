#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b120：4.3.4 刊物述评与会后评论分工 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-296'
EV1 = 'EV-DB-004088'
EV2 = 'EV-DB-004089'
TARGET = 'SS-0001037'
BATCH = '008-7-fill-v07c4-b120-20261213'

claim_text = (
    'OSR 的刊物述评与会后评论在“时、人、体、读、用”五面分工互补：会后评论紧贴会期、多出亲历者（主席与程序主席）、'
    '体近通报、读者欲知会况、用于存档；刊物述评缓于会后、多出编者与评者、体近论文、读者欲知定位、用于评价。'
    'OSR 整期即会议录时（如 1973-10 第 7 卷第 4 期）二者重叠，一人两职、一体两面；快评见“当时人如何看”，慢评见“后来人如何看”，'
    'UNIX 首论之“normal, polite applause”与“elegant”之落差即经典化起点。'
)

ev1_quote = ('SIGPLAN/SIGOPS Workshop on Programming Languages and Operating Systems held in Savannah, Georgia, '
             'on April 9-12. Chair: Robert M. Graham, The City College')
ev1_fact = 'SIGOPS 编年记 1973-04 Savannah 联合 workshop，主席 Graham。'

ev2_quote = ('Fifth Symposium on Operating Systems Principles (SOSP) held November 19-21 in Austin, Texas. '
             'General Chair: J. C. Browne, University of Texas Program Chairs: J. C. Browne, University of Texas, '
             'and Juan Rodrigues-Rosell, IBM Research')
ev2_fact = 'SIGOPS 编年记 1975-11 第五届 SOSP 之主席与程序主席。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:1'), (EV2, ev2_quote, ev2_fact, 'block:2')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:10532', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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