INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b060：T317 V59 第 7 章 55 题候选（165 行）',
       'V59 第 7 章（商业利用、闭源分发、采用案例、AGPL、云端定性、零回馈、规模估算）55 小节候选落 title_candidate/V59-ch7.tsv；尾簇≤3、重名 0、C8c 0。V59 余 2 章（102 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
