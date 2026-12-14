#!/usr/bin/env python3
"""008-8 claim 注册（g8-b143）：FreeBSD 2000 年核心团队选举公告 → V57.1.7.2。

source 复用 SRC-rowmine:freebsd-announce.messages.2574801；source_chapter 新建；
evidence／claim／claim_evidence 各两行，id 在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'
SRC = 'SRC-rowmine:freebsd-announce.messages.2574801'


def quote(p):
    s = open(p, encoding='utf-8', newline='').read()
    # 源存档行尾为 CR CR LF；库内 quote 惯例为 LF（仅行尾归一，字符内容不变）
    s = s.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
    assert '\r' not in s
    return s


QA = quote('script/008_8/_quote_v172_a.txt')
QB = quote('script/008_8/_quote_v172_b.txt')

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                [scmax + 1, SRC, 57, 1, '1.7.2', 'used'])
    claims = [
        (f'CL-RM-{cmax + 1:06d}', f'EV-SUP-{emax + 1:06d}',
         'FreeBSD 于 2000 年 10 月 18 日在 Monterey 宣布新核心团队当选，为首届由开发者选举产生；新成员 Greg Lehey、Warner Losh、Mike Smith、Robert Watson，连任者 Satoshi Asami、David Greenman、Jordan Hubbard、Doug Rabson、Peter Wemm。',
         QA, 'election'),
        (f'CL-RM-{cmax + 2:06d}', f'EV-SUP-{emax + 2:06d}',
         '同一公告说明：核心团队由 FreeBSD committers（正式开发人员，直接访问源码仓库并承担多数开发）选举产生；此前核心团队为自选董事会，只提供架构与行政方向。',
         QB, 'committers'),
    ]
    for i, (cid, eid, ctext, q, anchor) in enumerate(claims):
        con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
            evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
            created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [eid, SRC, anchor, q, 'en', ctext, 'quote', '2000-10-18', 'day', 0.9,
                     '008-8-g8-b143', 'checked', '2026-12-12T00:00:00', '2026-12-12T00:00:00', 'linked'])
        con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
            evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
            evidence_link_status, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [cid, ctext, 'FACT', '2000-10-18', '2000-10-18', 'day', 'L4',
                     '公告为项目官方自述；允许表述“公告称……”，禁写“必然”。',
                     'supported', '008-8-g8-b143', 'gate:008-8-pilot',
                     '2026-12-12T00:00:00', '2026-12-12T00:00:00', 'linked',
                     '2000-10-18', '2000-10-18', 'high', '2000-10-18'])
        con.execute('INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?,?,?,?,?)',
                    [cemax + 1 + i, cid, eid, 'unspecified', '2026-12-12T00:00:00'])
    con.execute('COMMIT')
    print('COMMITTED', [(c[0], c[1]) for c in claims])
except Exception as e:
    con.execute('ROLLBACK')
    print('ROLLED BACK:', e)
    raise
finally:
    con.close()
