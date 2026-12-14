INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b024：T307 补块批10 三条 ROW_MINE（V06 2.1.5×2、2.4.4）',
       'outline_writer（批 t307-g8-b010-20261208）：pk 138766（WG15 RGCPA 报告）与 pk 139800（IEEE 1003.0 指南报告）→2.1.5 第 8、9 块；pk 6605（旧金山会议拨号邮件中继 RFP）→2.4.4 第 9 块。fill_link_g8 累计 27 行；guard-path 写前后 PASS（7 表 3 001 行）；md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
