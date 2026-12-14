#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b128：5.1.4 传记材料可得程度 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-304'
EV1 = 'EV-DB-004104'
EV2 = 'EV-DB-004105'
TARGET = 'SS-0001047'
BATCH = '008-7-fill-v07c5-b128-20261213'

claim_text = (
    'Thompson 与 Ritchie 的传记材料散处五层：自述（Ritchie 主页 Some material 与 History）、访谈（Mahoney 十四人之 precis／transcript）、'
    '奖项（AM Turing 页生卒学历荣誉）、纪念（In Memoriam 家属辞与讣闻）、论文与档案（CACM 1974／BSTJ 1978／手册／CHM 口述史目录）。'
    '可得程度分五级（即取／可寻／须访／须辨／不可得），并有技术偏、英文偏、机构偏；Ritchie 材料厚而多技术，Thompson 材料厚而多荣誉，'
    '早期贡献者薄厚不一，治传须“五级并计、以缺为引”。'
)

ev1_quote = ("Various things I've been involved with are available in HTML, PostScript or PDF. Some are papers of mine "
             'or by others, some are just interesting incunabula.')
ev1_fact = 'Ritchie 自建材料栏记其所涉材料之可得格式与类别。'

ev2_quote = ("`The Evolution of the Unix Time-sharing System,' an account of developments during 1968-1973. "
             'browsable, or printable PostScript or PDF.')
ev2_fact = '清单列 1968—1973 发展自述之可得形态。'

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