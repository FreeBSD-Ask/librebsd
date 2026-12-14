INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b078：T317 V71 收敛遍 2（第 2 章 40 题，存储厂商）',
       'V71 第 2 章 40 题全量重拟落 title_candidate/V71-conv2.tsv：的题 92.9→85.3%、8-12 字 74.2→71.6%；尾簇≤3、重名 0。V71 余 145 题待收敛。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
