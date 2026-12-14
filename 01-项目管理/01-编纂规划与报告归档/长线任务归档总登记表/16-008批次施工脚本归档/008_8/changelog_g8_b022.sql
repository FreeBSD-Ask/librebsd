INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b022：T307 补块批8 三条 ROW_MINE（V06 2.1.5／2.4.4／2.4.5）',
       'outline_writer（批 t307-g8-b008-20261208）：pk 6205（达拉斯住宿费之辩）→2.4.4 第 8 块；pk 114387（可变权进程论文作者回应，Parasight 动机）→2.4.5 第 1 块；pk 138361（PASC 主席报告：参与度下降、27 项标准完成、SEC 新结构）→2.1.5 第 5 块。fill_link_g8 累计 22 行；guard-path 写前后 PASS（7 表 2 996 行）；md-bold-spacing／anchor-pair-order／outline-landing 19 项 PASS。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
