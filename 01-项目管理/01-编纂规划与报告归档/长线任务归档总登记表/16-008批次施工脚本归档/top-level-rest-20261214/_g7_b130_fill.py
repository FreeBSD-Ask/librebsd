#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b130：5.2.1 工具传统自述文献 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-306'
EV1 = 'EV-DB-004106'
EV2 = 'EV-DB-004107'
TARGET = 'SS-0001049'
BATCH = '008-7-fill-v07c5-b130-20261213'

claim_text = (
    '工具传统之“自述文献”有四类：回忆与访谈（McIlroy 1964 管道之想与 Thompson 1972 之实，两说并陈）、教材（Kernighan 与 Plauger'
    '《Software Tools》1976 以可移植为纲、Kernighan 与 Pike《The UNIX Programming Environment》1984 以 UNIX 环境为纲，版本差即时代差）、'
    '丛书与自述页（Kernighan 任 Prentice Hall Software Series 顾问，见他人著作扉页）、自述性技术文（如排版工具“数事汇流”之自述）。'
    '其用三层（定源／见法／见人），其限三层（自我叙述／成功者视角／内部视角），须与他述、文档代码、外部文献三配。'
)

ev1_quote = ('The confluence of several things made that work out pretty well. One was that C was just becoming fairly usable. '
             'The yacc parser generator had just appeared and pipes had just been invented.')
ev1_fact = 'Salus 引当事人自述排版工具之成乃 C、yacc、管道三事汇流。'

ev2_quote = 'All these things taken together made this a feasible way to do business.'
ev2_fact = 'Salus 引自述：诸事相合使此事可行。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:434'), (EV2, ev2_quote, ev2_fact, 'block:434')]:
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