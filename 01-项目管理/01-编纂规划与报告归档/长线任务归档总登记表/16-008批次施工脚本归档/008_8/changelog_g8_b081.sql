INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b081：T317 V69 收敛遍 1a（36 题）',
       'V69 第 1 章 1.1—1.6 共 36 题全量重拟（文档集、man 检索、官方手册、开发者／移植手册、文档页、问答），落 title_candidate/V69-conv1a.tsv：的题 96.6→93.5%、8-12 字 95.6→93.3%；尾簇“缺口／并列”经 2 题改写消解。V69 余 490 题待收敛。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
