INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b082：T317 V69 收敛遍 1b（37 题）',
       'V69 第 1 章 1.7—1.12 共 37 题全量重拟（DragonFly 手册、文档项目治理、团队、名录），落 title_candidate/V69-conv1b.tsv：的题 93.5→90.3%、8-12 字 93.3→92.6%；尾簇≤3、重名 0。V69 余 453 题待收敛。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
