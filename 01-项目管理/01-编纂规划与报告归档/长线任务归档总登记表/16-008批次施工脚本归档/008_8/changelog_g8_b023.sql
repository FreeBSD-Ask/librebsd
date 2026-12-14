INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b023：T307 补块批9 两条 ROW_MINE（V06 2.1.5 标准报告），210812 剔除',
       'outline_writer（批 t307-g8-b009-20260812 误；实 20261208）：pk 138692（POSIX.0 指南报告：15A 问责稿→第 16 稿再循环）与 pk 139708（IEEE 1003.3 测试方法报告）→2.1.5 第 6、7 块。过程：pk 210812 正文为 PPPoE 求助帖，经 claim 自身的 source_id 核实属 tech-kern.messages.210812（同名 pk 跨库撞号），剔除未写。另对已写 20 条 claim 做 source 归属批量复核，全部 usenet_mail。fill_link_g8 累计 24 行；guard-path 写前后 PASS（7 表 2 998 行）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
