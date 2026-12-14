#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b124：4.4.5 会讯连续记录 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-300'
EV1 = 'EV-DB-004096'
EV2 = 'EV-DB-004097'
TARGET = 'SS-0001043'
BATCH = '008-7-fill-v07c4-b124-20261213'

claim_text = (
    '早期会讯为共同体研究提供“连续文本”：以“期号—日期—名单”三列（n1 1975-07 至 v2n5 1977-06、再入 1977-07《;login:》首期；'
    '名单 37→60→80→138 名）构成时间骨架，可为成员网络、软件交换、会议通告、组织化四类研究提供可结论的底稿；'
    '文本基础分原件、扫描、OCR、著录四层；改名与缺件为断点，然骨架可“按目重建”，断点不损连续。'
)

ev1_quote = ('UNIX News, volume 2, number 5, published in June 1977 by Professor Melvin Ferentz of Brooklyn College of CUNY, '
             'was the last issue of the newsletter under that title.')
ev1_fact = 'Salus 记 v2n5（1977-06）为该题末刊。'

ev2_quote = 'In July 1977, the first issue of ;login: The UNIX Newsletter, appeared.'
ev2_fact = 'Salus 记 1977-07《;login: The UNIX Newsletter》首期出。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:2'), (EV2, ev2_quote, ev2_fact, 'block:2')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:11614', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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