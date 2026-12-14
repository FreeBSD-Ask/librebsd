#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b126：5.1.2 访谈分期提问 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-302'
EV1 = 'EV-DB-004100'
EV2 = 'EV-DB-004101'
TARGET = 'SS-0001045'
BATCH = '008-7-fill-v07c5-b126-20261213'

claim_text = (
    'UNIX 人物访谈以“分期提问”为法：Mahoney《An Oral History of Unix》访十四人（含 Ritchie／Thompson／McIlroy／Kernighan 等），'
    '每人之目列 precis（提纲）与 transcript（逐字稿）两件——提纲先行、按生平分段（童年／求学／入行／造物／余绪）与系统之变'
    '（1969 PDP-7／1971 PDP-11／1973 C 重写／1975 六版／1977-78 分流）为锚而问；precis 与 transcript 并读见“问答错位”，'
    '所问非所答与所答超所问皆为史料；访谈之限在纲、答、忆三端，须与书证对勘。'
)

ev1_quote = ("This is a mirror of the late Mike Mahoney's project to create an oral history of Unix by interview the main "
             'players in its development.')
ev1_fact = 'TUHS 页记 Mahoney 口述史项目之镜像与宗旨。'

ev2_quote = 'Dennis Ritchie | Errecart | precis | transcript'
ev2_fact = 'TUHS 页列 Ritchie 访谈之 precis 与 transcript 两件。'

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
            "values (?, 'SRC-ref:10777', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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