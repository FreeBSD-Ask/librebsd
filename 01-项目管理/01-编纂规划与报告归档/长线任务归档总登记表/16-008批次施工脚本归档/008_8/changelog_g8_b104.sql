INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b104：V59 第 2 章 45 题全量新拟（225 行）',
       '第 2 章（条款文本演变）45 题全部重新设计落 V59-ch2r.tsv；尾簇“限度／考察／分析”各 ×4 经 3 题改写消解。全卷投影：的题 63.1%、8-12 字 68.9%（自 70.4% 降）。余 7 章（341 题）按同法推进。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
