#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b075：12.1.2 填充落库（源＝Toomey ref1636）"""
import duckdb

CLAIM = 'CL-4-254'
EV1 = 'EV-DB-004004'
EV2 = 'EV-DB-004005'
TARGET = 'SS-0001190'
BATCH = '008-7-fill-v07c12-b078-20261212'

claim_text = (
    '文本挖掘适用于大规模语料而有边界：Spinellis 仓库覆盖 1972 年起（5 000 行内核）至 2016 年（2 700 万行）、'
    '496 000 次提交／2 523 次合并；边界在时间（1972 起，不含 1969—1971 PDP-7）、完整性（V2 碎片 vs V6 全本）、'
    '表征（源码层不含设计文档与口述）、方法（工具假设）；结论须标所据版本与所默认条件。'
)

ev1_quote = 'covering the period from its inception in 1972 as a five thousand line kernel, to 2016 as a widely-used 27 million line system.'
ev1_fact = 'Spinellis 记仓库覆盖 1972 起至 2016。'

ev2_quote = 'The 2nd Edition (June 12, 1972) source code has only survived in the form of fragments.'
ev2_fact = 'Spinellis 记第二版源码仅存碎片。'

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
            "values (?, 'SRC-ref:902', 'block:1', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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