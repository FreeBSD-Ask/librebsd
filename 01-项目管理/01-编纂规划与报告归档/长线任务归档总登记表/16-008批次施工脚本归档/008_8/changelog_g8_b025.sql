INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b025：T307 补块批11 两条 ROW_MINE（V06 2.4.2／1.1.3）',
       'outline_writer（批 t307-g8-b011-20261208）：pk 16082（Dan Klein RISC/CISC 论文转述）→2.4.2 第 6 块；pk 7712（include 文件专利之问）→1.1.3 第 9 块。不收：pk 140602（POSIX 信号替代问答，宿主 2.3.1 为 skeleton）、pk 6571（纯会议排期询问）。fill_link_g8 累计 29 行；guard-path 写前后 PASS（7 表 3 003 行）；md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
