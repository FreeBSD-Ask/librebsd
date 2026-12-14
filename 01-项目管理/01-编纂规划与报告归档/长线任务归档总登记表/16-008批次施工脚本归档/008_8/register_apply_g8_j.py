#!/usr/bin/env python3
"""008-8 claim 注册（g8-b152）：1995 年“What is BSD?”商标讨论 → V57.1.4.4。

复用 SRC-rowmine:usenet_mail.messages.185136；新增 source_chapter（V57 1.4.4）、
两条 evidence／claim（L3）与 claim_evidence；id 在事务内取 max+1。
"""
import duckdb

DB = '04-现代研究文献/historical_claims.duckdb'
SRC = 'SRC-rowmine:usenet_mail.messages.185136'


def quote(p):
    s = open(p, encoding='utf-8', newline='').read()
    s = s.replace('\r\r\n', '\n').replace('\r\n', '\n').replace('\r', '\n').rstrip('\n')
    assert '\r' not in s
    return s


QA = quote('script/008_8/_quote_v144_a.txt')
QB = quote('script/008_8/_quote_v144_b.txt')

con = duckdb.connect(DB)
try:
    con.execute('BEGIN TRANSACTION')
    cmax = con.execute("SELECT max(CAST(split_part(claim_id,'-',3) AS BIGINT)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0]
    emax = con.execute("SELECT coalesce(max(CAST(split_part(evidence_id,'-',3) AS BIGINT)),0) FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'").fetchone()[0]
    cemax = con.execute('SELECT max(id) FROM claim_evidence').fetchone()[0]
    scmax = con.execute('SELECT max(id) FROM source_chapter').fetchone()[0]
    con.execute('INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type) VALUES (?,?,?,?,?,?)',
                [scmax + 1, SRC, 57, 1, '1.4.4', 'used'])
    claims = [
        (f'CL-RM-{cmax + 1:06d}', f'EV-SUP-{emax + 1:06d}',
         '1995 年讨论中，Kaleb Keithley 建议 FreeBSD／NetBSD 先请商标律师再与 BSDI 签约，认为 BSDI 对 BSD 商标的主张可能无效或很弱。',
         QA, 'trademark-advice'),
        (f'CL-RM-{cmax + 2:06d}', f'EV-SUP-{emax + 2:06d}',
         '同一讨论说明：商标所有权的实际效果仅是阻止后来者把 BSD 用作产品名；在商标获准前已使用者依美国商标法可继续使用，通常受地域限制。',
         QB, 'trademark-scope'),
    ]
    for i, (cid, eid, ctext, q, anchor) in enumerate(claims):
        con.execute('''INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text,
            evidence_kind, event_date, event_date_precision, confidence, extracted_by, extraction_review,
            created_at, updated_at, link_status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [eid, SRC, anchor, q, 'en', ctext, 'quote', '1995', 'year', 0.8,
                     '008-8-g8-b152', 'checked', '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked'])
        con.execute('''INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision,
            evidence_level, wording_gate, status, created_by, reviewed_by, created_at, updated_at,
            evidence_link_status, date_start, date_end, date_certainty, date_display)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
                    [cid, ctext, 'FACT', '1995', '1995', 'year', 'L3',
                     '邮件列表一般讨论；允许表述“有讨论者认为……”，禁写“必然”。',
                     'supported', '008-8-g8-b152', 'gate:008-8-pilot',
                     '2026-12-13T00:00:00', '2026-12-13T00:00:00', 'linked',
                     '1995-01-01', '1995-12-31', 'low', '1995'])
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
