#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b125：5.1.1 图灵奖颂词 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-301'
EV1 = 'EV-DB-004098'
EV2 = 'EV-DB-004099'
TARGET = 'SS-0001044'
BATCH = '008-7-fill-v07c5-b125-20261213'

claim_text = (
    '图灵奖颂词是人物评价的官方文本：1983 年度 ACM 颁奖词定 Ritchie 与 Thompson 共创“generic operating systems theory '
    'and specifically for the implementation of the UNIX operating system”——“理论＋实现＋UNIX”三位；“generic”把可移植升为理论之名，'
    '然其宽以 PDP-11 类小型机为限；“specifically”见 theory 先、implementation 后之序；两人并署见共创；'
    '官方之“力”在机构之誉、制度之录、引用之锚，其“限”在句短、褒体、时点之断，引之须配讣闻、自述与学术评。'
)

ev1_quote = ('With Ken Thompson, for their development of generic operating systems theory and specifically for the '
             'implementation of the UNIX operating system.')
ev1_fact = 'ACM 图灵奖 1983 年度 Ritchie 页 CITATION 原文。'

ev2_quote = ('It began in 1969 when Ken Thompson discovered a little-used PDP-7 computer and set out to fashion '
             'a computing environment that he liked.')
ev2_fact = '官方页引 Ritchie 自述 UNIX 起于 1969 年 Thompson 之于 PDP-7。'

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
            "values (?, 'SRC-ref:11615', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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