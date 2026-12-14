#!/usr/bin/env python3
"""008-8 claim 注册（g8-b145）：NetBSD core 撤销 Theo 提交权声明与 1995 年三条件说明 → V57.1.7.1。

网页源无本地件，namespace 用 web（SRC-web:N，任务书披露）；id 均在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'


def quote(p):
    s = open(p, encoding='utf-8', newline='').read()
    s = s.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
    assert '\r' not in s
    return s


QA = quote('script/008_8/_quote_v171_a.txt')
QB = quote('script/008_8/_quote_v171_b.txt')

SOURCES = [
    ('SRC-web:1', 'netbsd-users: Theo De Raadt（1994-12-23，Adam Glass）',
     'Adam Glass', 'https://mail-index.netbsd.org/netbsd-users/1994/12/23/0000.html', '1994-12-23'),
    ('SRC-web:2', 'port-sparc: Re: theo\'s changes（1995-05-25，Chris Demetriou）',
     'Chris G Demetriou', 'https://mail-index.netbsd.org/port-sparc/1995/05/25/0003.html', '1995-05-25'),
]

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    for k, (sid, title, author, url, d) in enumerate(SOURCES):
        con.execute('''INSERT INTO raw_source (source_id, namespace, title, source_type, carrier, source_layer,
            source_date, date_precision, author, first_hand, contemporary, retrospective, provenance_url,
            acquired_at, acquisition_method, banned_source, doubt_flag, created_at, updated_at,
            locator_kind, revision, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [sid, 'web', title, 'mailing_list', 'web', 1, d, 'day', author, True, True, True, url,
                     '2026-12-13', 'web_fetch', False, False, '2026-12-13T00:00:00', '2026-12-13T00:00:00',
                     'url', 1, 'unknown', d])
        con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                    [scmax + 1 + k, sid, 57, 1, '1.7.1', 'used'])
    claims = [
        (f'CL-RM-{cmax + 1:06d}', f'EV-SUP-{emax + 1:06d}', 'SRC-web:1', f'url:{SOURCES[0][3]}',
         'NetBSD core 于 1994 年 12 月 20 日要求 Theo de Raadt 辞去项目职务；12 月 23 日 Adam Glass 公开声明，称决定源于其长期对用户与开发者之粗暴与滥用，并肯定其 SPARC 支持与大量代码贡献。',
         QA, '1994-12-23'),
        (f'CL-RM-{cmax + 2:06d}', f'EV-SUP-{emax + 2:06d}', 'SRC-web:2', f'url:{SOURCES[1][3]}',
         '1995 年 5 月 Chris Demetriou 说明：只有在 Theo 承诺不虐待骚扰用户与开发者、努力与 core 沟通、且 core 相信其不扰乱源码树三项条件全部满足时，才会恢复其 CVS 树访问权。',
         QB, '1995-05-25'),
    ]
    for i, (cid, eid, sid, anchor, ctext, q, d) in enumerate(claims):
        con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
            evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
            created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [eid, sid, anchor, q, 'en', ctext, 'quote', d, 'day', 0.9,
                     '008-8-g8-b145', 'checked', '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked'])
        con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
            evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
            evidence_link_status, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [cid, ctext, 'FACT', d, d, 'day', 'L4',
                     '当事人公开声明；允许表述“声明称……”，禁写“必然”。',
                     'supported', '008-8-g8-b145', 'gate:008-8-pilot',
                     '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked',
                     d, d, 'high', d])
        con.execute('INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?,?,?,?,?)',
                    [cemax + 1 + i, cid, eid, 'unspecified', '2026-12-13T00:00:00'])
    con.execute('COMMIT')
    print('COMMITTED', [(c[0], c[1]) for c in claims])
except Exception as e:
    con.execute('ROLLBACK')
    print('ROLLED BACK:', e)
    raise
finally:
    con.close()
