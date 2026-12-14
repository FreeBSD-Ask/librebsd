#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b073：13.4.5 填充落库"""
import duckdb

CLAIM = 'CL-4-250'
EV1 = 'EV-DB-003996'
EV2 = 'EV-DB-003997'
TARGET = 'SS-0001223'
BATCH = '008-7-fill-v07c13-b073-20261212'

claim_text = (
    '边界面的逐节核查按五关清单执行：归属、证据可溯、他系标清、争议登记、与别节冲突；'
    '结果为确认／补正／开放三种，均须落账；Salus 记文件系统工作文档抄录成文与“UNICS”改“UNIX”归属不可考，'
    '示核查可把“据说”逼成“可核”，不可考亦是诚实结论；核查管记录可信，不等于史实已证。'
)

ev1_quote = (
    'So we got back these...descriptions and they were copied, and we each had copies of them '
    'and they became the working document for the file system—which was just built in a day or '
    'two on the PDP-7'
)
ev1_fact = 'Salus 记文件系统工作文档经抄录成文。'

ev2_quote = (
    'several people have told me that Brian Kernighan changed the spelling, but Kernighan said '
    'that no one recalls whose idea the change to UNIX was'
)
ev2_fact = '“UNICS”改“UNIX”归属不可考，Kernighan 亦不复记。'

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
            "values (?, 'SRC-ref:810', 'block:80', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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