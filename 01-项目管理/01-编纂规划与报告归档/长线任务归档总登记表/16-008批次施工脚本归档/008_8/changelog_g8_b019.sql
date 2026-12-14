INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b019：T307 补块批5 三条 ROW_MINE（V06 1.1.1／1.1.3／2.1.5）',
       'outline_writer（批 t307-g8-b005-20261208）：pk 8043（1991 夏季会议程修订＋协会官方自述：1975 创立等）→1.1.1 第 2 块；pk 140534（Quarterman：1986 年起 IEEE P1003 机构代表）→1.1.3 第 8 块；pk 138337（POSIX.1 工作组 1994-10 西雅图会议新人视角报告）→2.1.5 第 3 块。门禁：md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。fill_link_g8 累计 13 行；guard-path 写前后 PASS（7 表 2 987 行）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
