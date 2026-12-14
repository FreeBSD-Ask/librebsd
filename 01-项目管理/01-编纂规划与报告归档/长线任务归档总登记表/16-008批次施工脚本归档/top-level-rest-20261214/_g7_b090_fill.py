#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-266'
EV1 = 'EV-DB-004028'
EV2 = 'EV-DB-004029'
TARGET = 'SS-0001203'
BATCH = '008-7-fill-v07c12-b090-20261212'

claim_text = (
    'Spinellis 记仓库导入的关系字段（文件↔贡献者、登录名↔全名与邮箱）与核验要求（checkout 须与原始数据相符）；'
    '示数字化面著录须记关系字段并逐项核验，方可使史料可引、可核、可复现。'
)

ev1_quote = 'the mapping of files to contributors (see Fig. 9); the mapping between contributor login names and their full names and email (see Fig. 11);'
ev1_fact = 'Spinellis 记导入须记文件与贡献者、登录名与全名的映射。'

ev2_quote = 'Verify that the checked out version of the new data source from the history repository matches the original data.'
ev2_fact = 'Spinellis 记须核验 checkout 版本与原始数据相符。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:51'), (EV2, ev2_quote, ev2_fact, 'block:66')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:902', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-12 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()