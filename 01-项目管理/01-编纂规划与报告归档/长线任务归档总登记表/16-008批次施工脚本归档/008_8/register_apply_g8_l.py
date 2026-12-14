#!/usr/bin/env python3
"""008-8 claim 注册（g8-b154）：包集合月报续段 → V57.1.5.5。

复用 SRC-rowmine:usenet_mail.messages.185815／186234；新增 source_chapter ×2（V57 1.5.5）、
两条 evidence／claim（L3）与 claim_evidence；id 在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'


def quote(p):
    s = open(p, encoding='utf-8', newline='').read()
    s = s.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
    assert '\r' not in s
    return s


ROWS = [
    ('SRC-rowmine:usenet_mail.messages.186234', '1998-07-01', '1998-07-01', 'helper-automation',
     quote('script/008_8/_quote_v155_a.txt'),
     '1998 年 6 月月报续称：更新 Motif／Lesstif 使用、支持 make -k 构建、自动处理手册页（自 PLIST 取得，不必在包 Makefile 重复指定），并仅在必要时更新 README.html。'),
    ('SRC-rowmine:usenet_mail.messages.185815', '1999-03-03', '1999-03-03', 'notable-additions',
     quote('script/008_8/_quote_v155_b.txt'),
     '1999 年 2 月月报列出显著新增包：communicator 与 navigator、更多交叉编译环境、delegate、nessus、netname、trn。'),
]

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    for i, (src, d, de, anchor, q, ctext) in enumerate(ROWS):
        con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                    [scmax + 1 + i, src, 57, 1, '1.5.5', 'used'])
        eid = f'EV-SUP-{emax + 1 + i:06d}'
        cid = f'CL-RM-{cmax + 1 + i:06d}'
        con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
            evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
            created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [eid, src, anchor, q, 'en', ctext, 'quote', d, 'day', 0.75,
                     '008-8-g8-b154', 'checked', '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked'])
        con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
            evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
            evidence_link_status, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [cid, ctext, 'FACT', de, de, 'day', 'L3',
                     '邮件列表讨论／月报；允许表述“月报称……”，禁写“必然”。',
                     'supported', '008-8-g8-b154', 'gate:008-8-pilot',
                     '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked',
                     de, de, 'medium', de])
        con.execute('INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at) VALUES (?,?,?,?,?)',
                    [cemax + 1 + i, cid, eid, 'unspecified', '2026-12-13T00:00:00'])
        print('row', i, cid, eid)
    con.execute('COMMIT')
    print('COMMITTED')
except Exception as e:
    con.execute('ROLLBACK')
    print('ROLLED BACK:', e)
    raise
finally:
    con.close()
