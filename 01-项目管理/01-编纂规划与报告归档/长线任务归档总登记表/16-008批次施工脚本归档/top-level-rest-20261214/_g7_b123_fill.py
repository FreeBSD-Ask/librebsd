#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""008-7 g7-b123：4.4.4 存本稀少与档案瓶颈 填充落库（源＝ref10532 SIGOPS History 块 0/1）"""
import duckdb

CLAIM = 'CL-4-299'
EV1 = 'EV-DB-004094'
EV2 = 'EV-DB-004095'
TARGET = 'SS-0001042'
BATCH = '008-7-fill-v07c4-b123-20261213'

claim_text = (
    '早期《UNIX NEWS》存本稀少，档案状况成为研究瓶颈：首刊 circulation 37、双月刊奇数月末寄出，纸张为紫色油印散页、'
    '其时用户组尚无正式名与存档之制；现存靠私人收藏转公藏（Salus 自藏首刊）、镜像站汇总（SFU PUPS／TUHS／toad.com）与学会重印'
    '（USENIX 2015 年 40 周年）三途。档案瓶颈并含“零字节占位”之缺件（本库早期 ;login: 期号多为 0 字节）与 OCR 之损'
    '（v2n5 将 Volume／Number／June 等误识），须逐件验存本、回看扫描页。'
)

ev1_quote = ('UNIX News, July 20, 1975 This mailing is the first “permanent” issue of the UNIX NEWS. '
             'As previously announced, this will be a bimonthly, mailed at the end of each odd month.')
ev1_fact = 'Salus 重印首刊，记其为“permanent”首期与双月刊寄送。'

ev2_quote = ('The original letter went to approximately 76 people, all but 6 of whom responded. '
             'Subsequent letters recently went to 20 new installations and, to date the mailing list contains 37 names.')
ev2_fact = 'Salus 记原信 76 人、名单 37 人（印数即存本上限）。'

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
            "values (?, 'SRC-ref:11614', ?, ?, 'en', ?, 'fact', 0.85, 'agent', 'checked', now(), now(), 'linked')",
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