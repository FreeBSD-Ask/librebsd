INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b021：T307 补块批7 三条 ROW_MINE（V06 2.4.1／2.4.2／2.4.4）',
       'outline_writer（批 t307-g8-b007-20261208）：pk 5759（Henry Spencer 反问 OSF 所谓 BOF 实为讲座）→2.4.4 第 7 块；pk 6316（1985 丹佛冬季会教程演讲者征集）→2.4.1 第 5 块；pk 123231（Leong／Tham 硬件口令破解论文转述）→2.4.2 第 5 块。fill_link_g8 累计 19 行；guard-path 写前后 PASS（7 表 2 993 行）；md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
