#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b064：13.3.1 填充落库（claim＋evidence＋claim_evidence＋fill_link）

一次性脚本，置 script/ 不入库。动态取号：claim CL-4-241；evidence EV-DB-003978/003979。
"""
import duckdb

CLAIM = 'CL-4-241'
EV1 = 'EV-DB-003978'
EV2 = 'EV-DB-003979'
TARGET = 'SS-0001214'
BATCH = '008-7-fill-v07c13-b064-20261211'

claim_text = (
    '方法论引用的线索集中于导论、致谢与书末说明：Salus 在导论自报叙事单位（三群／五群两视角）'
    '与体裁（社会学叙事而非编程史），并声明对各群“适当配重”；此类自报句是方法论文献的现场样本，'
    '读时宜先圈单位与体裁，再回正文抽查声明与操作是否一致。'
)

ev1_quote = (
    "In some sense, the history of Unix is the history of three groups: Bell Telephone "
    "Laboratories' Research Division, the Computer Systems Research Group of the University "
    "of California at Berkeley, and the UNIX Systems Group (and its descendants) at AT&T. "
    "From a different view, there are five groups: BTL Research, CSRG, USG, the users, and "
    "the outside world. I have tried to give appropriate weight to each in the following."
)
ev1_fact = 'Salus 自报叙事单位：三群与五群两视角，并声明对各群适当配重。'

ev2_quote = (
    'The following is not a history of programming. It is a sociological narrative. '
    'The nature of the individuals and their interactions is what made Unix vital.'
)
ev2_fact = 'Salus 自报体裁：社会学叙事，而非编程史。'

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
            "values (?, 'SRC-ref:810', 'block:54', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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
    print('claims db OK: claim=1 evidence=2 claim_evidence=2')
except Exception:
    con.execute('rollback')
    raise
finally:
    con.close()

con = duckdb.connect('04-现代研究文献/historical_claims_audit.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into fill_link (claim_id, target_uid, block_no, filled, link_ver, batch, audit_stamp) "
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-11 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK: fill_link=1')
except Exception:
    con.execute('rollback')
    raise
finally:
    con.close()
