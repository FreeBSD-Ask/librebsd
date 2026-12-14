INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b017：T307 补块批3 两条 ROW_MINE（V06 2.4.2），7959 幂等跳过',
       'outline_writer（批 t307-g8-b003-20261208）：pk 92921（CL-RM-026998，ksh 及编辑论文）与 pk 137140（CL-RM-045758，Pax 1.1）→2.4.2 第 2、3 块；pk 7959（CL-RM-020008）在 1.1 已有同 claim 锚，幂等跳过（已存在 1／新增 2）。门禁：md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。fill_link_g8 累计 7 行；guard-path 写前后 PASS（7 表 2 981 行）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
