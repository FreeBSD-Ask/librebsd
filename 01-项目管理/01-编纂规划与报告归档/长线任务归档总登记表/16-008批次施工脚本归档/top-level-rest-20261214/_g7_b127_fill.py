#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b127：5.1.3 纪念文叙事框架 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-303'
EV1 = 'EV-DB-004102'
EV2 = 'EV-DB-004103'
TARGET = 'SS-0001046'
BATCH = '008-7-fill-v07c5-b127-20261213'

claim_text = (
    '纪念文本以四体为框架：机构（Bell Labs 主页“In Memoriam”供场地而让位于家属哀辞）、家属（Ritchie 姐弟声明以“brother／geek／dry humor”去神化）、'
    '同侪（以事系人）与媒介（讣闻求速、专栏求深）。纪念之“偏”三端（成就偏／名人偏／颂词偏），“时”分三层（当年之情／数年之定位／再后之遗产），'
    '纪念由“私人之哀”而“机构之录”而“制度之誉”渐成“长线之制”。'
)

ev1_quote = 'Dennis died in early October, 2011. This is a note from his sister and brothers:'
ev1_fact = 'Bell Labs 官方页记 Ritchie 2011 年 10 月初逝世并转载家属声明。'

ev2_quote = ("Dennis was an unfailingly kind, sweet, unassuming, and generous brother--and of course a complete geek. "
             "He had a hilariously dry sense of humor, and a keen appreciation for life's absurdities--though his world view "
             'was entirely devoid of cynicism or mean-spiritedness.')
ev2_fact = '家属声明以家人之眼写其性格（去神化之体）。'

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
            "values (?, 'SRC-ref:11471', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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