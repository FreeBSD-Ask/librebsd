INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b061：T317 V59 第 8 章 44 题候选（132 行）',
       'V59 第 8 章（改许可、分叉、兼容破坏、迁移、路径依赖）44 小节候选落 title_candidate/V59-ch8.tsv；尾簇≤3、重名 0、C8c 0。V59 余第 9 章（58 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
