#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b118：4.3.2 述评栏体裁 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-294'
EV1 = 'EV-DB-004084'
EV2 = 'EV-DB-004085'
TARGET = 'SS-0001035'
BATCH = '008-7-fill-v07c4-b118-20261213'

claim_text = (
    'OSR 的述评栏承“专业组通讯”体裁：1969 年 2 月《SIGTIME Bulletin》改《SIGOPS Bulletin》，同年 11 月号（第 3 卷第 4 期）'
    '改称《Operating Systems Review》，名号升而体裁仍以短文、会议与 workshop 通告、报告、书评与转载为主；'
    '长篇研究论文由会议录（如 OSR 7(4)＝SOSP-4 会议录、OSR 15(5)＝SOSP 1981 proceedings）与 1983 年创刊之 TOCS 承接。'
    '通讯体之史料价值在“事件／人物／议题”三层：会期地点主席、官员更迭、workshop 题目，皆见学术议程之显影。'
)

ev1_quote = ('SIGTIME Bulletin becomes SIGOPS Bulletin effective February 1969; newsletter changed from SIGOPS Bulletin '
             'to Operating Systems Review, effective with the November issue (volume 3, no. 4).')
ev1_fact = 'SIGOPS 编年记通讯改刊名之沿革（1969-02 与 1969-11 v3n4）。'

ev2_quote = ('Workshop on Virtual Computer Systems held at Harvard University, March 26-27. '
             'Chair: Barbara Solomon, Honeywell Information Systems')
ev2_fact = 'SIGOPS 编年记 workshop 之会期、地点与主席，见通讯体通报之体裁。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:0'), (EV2, ev2_quote, ev2_fact, 'block:1')]:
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