INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b018：T307 补块批4 三条 ROW_MINE（V06 2.4.4×2、1.1.3）',
       'outline_writer（批 t307-g8-b004-20261208）：pk 7089（Women''s BOF）与 pk 60589（AT&T BOF：region 被 VM 取代）→2.4.4 第 4、5 块；pk 7846（软件专利会员问卷）→1.1.3 第 7 块。门禁：md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。fill_link_g8 累计 10 行；guard-path 写前后 PASS（7 表 2 984 行）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
