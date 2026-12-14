#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-252'
EV1 = 'EV-DB-004000'
EV2 = 'EV-DB-004001'
TARGET = 'SS-0001186'
BATCH = '008-7-fill-v07c12-b076-20261212'

claim_text = (
    '复原成果须以四层著录：版本（第几版／何年／何机型）、文件集（11 个有文档内核源文件）、'
    '出处层级（纸本清单为原始、运行系统为派生，二者分列）、性质（复原 vs 释出，如 2008 TUHS 重建与 2002 Caldera 释出分条）；'
    '并附可复现入口与修订记录。'
)

ev1_quote = 'They were then transformed into the 11 documented source files that contain the kernel source code.'
ev1_fact = 'Toomey 记内核清单转为 11 个有文档源文件。'

ev2_quote = 'Therefore, there is a clear separation between the code in the paper listing and the code that produces a running system.'
ev2_fact = 'Toomey 记纸本清单与运行系统代码分列。'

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
            "values (?, 'SRC-ref:1636', 'block:20', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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