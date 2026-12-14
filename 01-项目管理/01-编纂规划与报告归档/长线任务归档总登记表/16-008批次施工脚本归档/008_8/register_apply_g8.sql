-- 008-8 claim 注册试点（V57.1.7.5 ← usenet pk 186549 OpenBSD 2.8 Released!）
-- g8-b140；水位锁 tag 008-8-g8-b140-register-pilot（claim 500098 由锁分配）
BEGIN TRANSACTION;
INSERT INTO source_chapter (id, source_id, vol, ch, sec, link_type)
VALUES (1000035620, 'SRC-rowmine:usenet_mail.messages.186549', 57, 1, '1.7.5', 'used');
INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, fact_text, evidence_kind,
                      event_date, event_date_precision, confidence, extracted_by, extraction_review,
                      created_at, updated_at, link_status)
VALUES ('EV-SUP-006050', 'SRC-rowmine:usenet_mail.messages.186549', 'usenet:186549',
        'This is our ninth OpenBSD release, and the eighth release which is
available on CDROM.  Our releases have been spaced six months apart,
and we plan to continue this timing.',
        'en',
        'OpenBSD 2.8 发布公告自述：这是第九个 OpenBSD 发行、第八个 CDROM 发行，发行间隔为六个月并将延续该节奏。',
        'quote', '2000-01-01', 'day', 0.9, '008-8-g8-b140', 'checked',
        '2026-12-12T00:00:00', '2026-12-12T00:00:00', 'linked');
INSERT INTO claim (claim_id, claim_text, claim_type, time_start, time_end, time_precision, evidence_level,
                   wording_gate, status, created_by, reviewed_by, created_at, updated_at,
                   evidence_link_status, date_start, date_end, date_certainty, date_display)
VALUES ('CL-RM-500098',
        'OpenBSD 2.8 发布公告称其发行间隔为六个月，并计划延续该节奏（2000 年 1 月）。',
        'FACT', '2000-01-01', '2000-01-01', 'day', 'L4',
        '公告为项目官方自述；允许表述“公告称……”，禁写“必然”。',
        'supported', '008-8-g8-b140', 'gate:008-8-pilot',
        '2026-12-12T00:00:00', '2026-12-12T00:00:00', 'linked',
        DATE '2000-01-01', DATE '2000-01-01', 'high', '2000-01-01');
INSERT INTO claim_evidence (id, claim_id, evidence_id, role, created_at)
VALUES (491691, 'CL-RM-500098', 'EV-SUP-006050', 'unspecified', '2026-12-12T00:00:00');
COMMIT;
