#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b117：4.3.1 由专业组主办的这份刊物 填充落库（源＝ref2341 著录块）"""
import duckdb

CLAIM = 'CL-4-293'
EV1 = 'EV-DB-004082'
EV2 = 'EV-DB-004083'
TARGET = 'SS-0001034'
BATCH = '008-7-fill-v07c4-b117-20261213'

claim_text = (
    '《Operating Systems Review》由 ACM 操作系统专业组（SIGOPS）主办、ACM 出版：其前身为 1965 年 SICTIME／SIGTIME，'
    '1968 年经 ACM 批准改 SIGOPS，1969 年 11 月号（第 3 卷第 4 期）起由《SIGOPS Bulletin》改称 OSR；'
    '长期兼作会议录载体（1973-10 SOSP-4 会议录即 OSR 7(4)；1981 年 OSR 15(5) 载文标 SOSP 1981 proceedings），'
    '体裁偏述评、通报与短文，UNIX 长篇系统论文多由会议录与学报承接。'
)

ev1_quote = 'Converting a Swap-Based System to do Paging (SIGOPS OSR 15(5))'
ev1_fact = '本库著录 OSR 15(5)（1981）所载 Babaoglu 与 Joy 之文，刊名冠 SIGOPS。'

ev2_quote = 'ACM SIGOPS Operating Systems Review, 1981, 15(5): 78-86. doi:10.1145/1067627.806595. (SOSP 1981 proceedings)'
ev2_fact = '著录见刊名 ACM SIGOPS Operating Systems Review、卷期 15(5) 与 SOSP 1981 proceedings 注。'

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
            "values (?, 'SRC-ref:2341', 'block:0', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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
        "values (?, ?, 1, true, 'fill_link_v0_20261207', ?, timestamp '2026-12-13 00:00:00')",
        [CLAIM, TARGET, BATCH],
    )
    con.execute('commit')
    print('audit db OK')
except Exception:
    con.execute('rollback'); raise
finally:
    con.close()