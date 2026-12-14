#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b070：13.4.2 填充落库"""
import duckdb

CLAIM = 'CL-4-247'
EV1 = 'EV-DB-003990'
EV2 = 'EV-DB-003991'
TARGET = 'SS-0001220'
BATCH = '008-7-fill-v07c13-b070-20261212'

claim_text = (
    '异系材料按论题取舍：实物的“Our Founders”牌须校正归属（Thompson 发起、Ritchie 与 Canaday 紧随、BTL 小组共成），'
    '并区分大体正确与精确、虚构与事实（开场故事“是虚构却离事实不远”）；按类型（实物／口述／文书）分立取舍原则，'
    '并留取舍之痕，校正依据不足者明言存疑。'
)

ev1_quote = (
    'The plate is labelled "Our Founders." In any general sense, this is correct, but to be precise, '
    'Thompson was the initiator, with Ritchie and Rudd Canaday very close by and with a small band '
    'of BTL staff making up the cohort.'
)
ev1_fact = 'Salus 校正“Our Founders”牌之归属。'

ev2_quote = 'While the opening tale is merely fiction, it is not dramatically off the mark.'
ev2_fact = 'Salus 辨开场故事是虚构却离事实不远。'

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
            "values (?, 'SRC-ref:810', 'block:72', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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