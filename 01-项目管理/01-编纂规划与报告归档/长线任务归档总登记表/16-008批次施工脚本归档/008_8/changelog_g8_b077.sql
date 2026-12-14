INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b077：T317 V71 收敛遍 1（第 1 章 40 题）',
       'V71 第 1 章 40 题全量重拟落 title_candidate/V71-conv1.tsv：的题 96.4→92.9%、8-12 字 76.9→74.2%；尾簇“范围／形态”连锁超限经 6 题改写消解。V71 余 185 题待收敛。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
