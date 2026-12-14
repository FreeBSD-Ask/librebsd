#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-253'
EV1 = 'EV-DB-004002'
EV2 = 'EV-DB-004003'
TARGET = 'SS-0001187'
BATCH = '008-7-fill-v07c12-b077-20261212'

claim_text = (
    '复原件须以原始档案逐层校验：档案来源（Bashkow 1972 扫描件、DeFelice 手写笔记）、清单可信度'
    '（清单有错，难判是否真跑过或二手重抄）、机型与手册（PDP-11/20 24K 核、RF-11／RK03、DC-11、TC-11）、'
    '可执行件；结论分已校／近似／存疑三级，并区分“档案所载”与“档案所示”。'
)

ev1_quote = 'While the paper listing of the first edition Unix kernel (and its analysis) was interesting in its own right, its discovery lead to the inevitable question: Can the kernel be restored to working order?'
ev1_fact = 'Toomey 记纸本清单引出“能否复原”之问。'

ev2_quote = "With the kernel's source code in machine-readable form and verified, the search for an assembler began."
ev2_fact = 'Toomey 记内核源码转机读并校验后方寻汇编器。'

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
            "values (?, 'SRC-ref:1636', 'block:14', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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