#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b119：4.3.3 评述接力 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-295'
EV1 = 'EV-DB-004086'
EV2 = 'EV-DB-004087'
TARGET = 'SS-0001036'
BATCH = '008-7-fill-v07c4-b119-20261213'

claim_text = (
    'OSR 的系统研究评述自 1969 年改称起至 1990 年代接力未断，三线并行：综述之线（转载名家述评，如 Lauer 与 Needham，'
    'OSR 13(2)，1979-04）、会议之线（workshop 与评述会，如 1979 年 SIGOPS 与 SIGSOFT 合办 Anecdotal History，主席 Neumann）、'
    '回顾之线（轶事史与口述史）；1981 年提议、1983 年创刊之 TOCS 分流体裁后，长篇立论归 TOCS、短讯评述归 OSR，两刊共承评述。'
    '“连续”以卷期／主题／编者／体裁／分流五判据合判，不以栏目名变判“断”。'
)

ev1_quote = ('SIGOPS-SIGSOFT Anecdotal History of Computer Systems held in conjunction with SOSP. '
             'Chair: Peter G. Neumann, SRI International')
ev1_fact = 'SIGOPS 编年记 1979 年轶事史会议与 SOSP 同办，主席 Neumann。'

ev2_quote = ('Transactions on Computer Systems (TOCS) proposed, rather than Transactions on Operating Systems (TOPS), '
             'and approved by ACM Publications Planning Committee.')
ev2_fact = 'SIGOPS 编年记 1981 年 TOCS 提议与出版规划委员会批准。'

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