#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b114：4.1.2 UNIX 论文的刊发脉络 填充落库（源＝Salus ref810#266）"""
import duckdb

CLAIM = 'CL-4-290'
EV1 = 'EV-DB-004076'
EV2 = 'EV-DB-004077'
TARGET = 'SS-0001025'
BATCH = '008-7-fill-v07c4-b114-20261213'

claim_text = (
    'UNIX“第一篇论文”的刊发次序为“手册—会议—期刊”：1973 年 2 月第三版《UNIX Programmer\'s Manual》先出，'
    '系统已装 16 站点（皆在 AT&T／西电内）；同年向 ACM SOSP 投摘要、10 月在 IBM Watson 研究中心报告；'
    '修订后于 1974 年 7 月刊于 CACM。次序见 UNIX 由内部文档而小圈会议而大圈期刊的渐次公开，'
    '署名（Thompson、Ritchie）与致谢（Morris、McIlroy、Ossanna 之 constant support）亦随之分立。'
)

ev1_quote = 'In February 1973 the Third Edition of the UNIX PROGRAMMER\'S MANUAL appeared.'
ev1_fact = 'Salus 记 1973 年 2 月第三版 UNIX 程序员手册出版，系统已装 16 站点。'

ev2_quote = ('Thompson and Ritchie (with the "constant support" of Bob Morris, Doug Mcllroy, and Joe Ossanna) '
             'submitted an abstract for a presentation to the ACM Symposium on Operating Systems Principles, '
             'to be held that October at the IBM Thomas J. Watson Research Center in Yorktown Heights, NY.')
ev2_fact = 'Salus 记 Thompson 与 Ritchie 向 ACM SOSP 投摘要，会议定于当年 10 月在 IBM Watson 中心举行。'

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
            "values (?, 'SRC-ref:810', 'block:266', ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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