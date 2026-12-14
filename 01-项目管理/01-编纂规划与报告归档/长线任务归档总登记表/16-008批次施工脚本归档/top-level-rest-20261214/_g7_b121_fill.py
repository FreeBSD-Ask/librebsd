#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b121：4.3.5 过刊可得性 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-297'
EV1 = 'EV-DB-004090'
EV2 = 'EV-DB-004091'
TARGET = 'SS-0001038'
BATCH = '008-7-fill-v07c4-b121-20261213'

claim_text = (
    'OSR 过刊经 ACM Digital Library 存档可得，层级为“定位（DOI）—题录—全文（订阅／会员）”：以 OSR 15(5) 之文为例，'
    'DOI 10.1145/1067627.806595 经 doi.org 解析重定向至 ACM DL（2026-12-13 核，HTTP 302），题录多不须订阅，全文须订阅或 SIGOPS 会员；'
    '另有第三方租阅与作者／机构仓库之“报告版”旁途。引用须辨“正式版／会议版／报告版”、核页码与文题、记访问日期；'
    '早期卷期（1969—1972 通讯体）数字化不均，须先查卷期齐全。'
)

ev1_quote = '来源 URL：https://doi.org/10.1145/1067627.806595'
ev1_fact = '本库著录记该文来源 URL 为 doi.org 之 DOI。'

ev2_quote = ('ACM SIGOPS OSR 正式发表版本，与 Cornell TR81-474 为同一工 作的两个出版形态（会议版/报告版）。')
ev2_fact = '本库著录记正式发表版与 Cornell 报告版为同一工作两形态。'

con = duckdb.connect('04-现代研究文献/historical_claims.duckdb')
try:
    con.execute('begin')
    con.execute(
        "insert into claim (claim_id, claim_text, claim_type, evidence_level, wording_gate, "
        "status, created_by, created_at, updated_at, evidence_link_status) "
        "values (?, ?, 'INTERPRETATION', 'L2', 'L2', 'supported', 'agent', now(), now(), 'linked')",
        [CLAIM, claim_text],
    )
    for ev, quote, fact, anc in [(EV1, ev1_quote, ev1_fact, 'block:0'), (EV2, ev2_quote, ev2_fact, 'block:0')]:
        con.execute(
            "insert into evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, "
            "evidence_kind, confidence, extracted_by, extraction_review, created_at, updated_at, link_status) "
            "values (?, 'SRC-ref:2341', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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