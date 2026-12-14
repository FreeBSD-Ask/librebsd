INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b020：T307 补块批6 三条 ROW_MINE（V06 2.1.5／2.4.2／2.4.4）',
       'outline_writer（批 t307-g8-b006-20261208）：pk 138349（POSIX 一致性测试报告：测试方法是否应标准化）→2.1.5 第 4 块；pk 97900（Dallas USENIX Dan Klein capa 论文）→2.4.2 第 4 块；pk 157409（波士顿 Usenix ORA 展台 4.4BSD-Lite 光盘捐 Gatekeeper）→2.4.4 第 6 块。过程发现 pk 232172 实属 tech-kern 邮件库（非 usenet_mail），按 0 信任核对源库后剔除，未写块。fill_link_g8 累计 16 行；guard-path 写前后 PASS（7 表 2 990 行）；md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
