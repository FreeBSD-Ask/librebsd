INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b051：T317 V58 第 7 章 b 半 29 题候选（87 行）',
       '7.8—7.14 共 29 小节候选落 title_candidate/V58-ch7b.tsv（逐条按论题设计，3 候选/节）。尾簇“形态／未见／边界”连锁超限经 5 题改写消解，重名 0、C8c 0。V58 余第 1、8、9 章（70 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
