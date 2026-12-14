INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b052：T317 V58 第 8 章 36 题候选（108 行）',
       'V58 第 8 章（移动与衍生平台）36 小节候选落 title_candidate/V58-ch8.tsv；尾簇“划分／限度／形态”经 3 题改写消解，重名 0、C8c 0。V58 余第 1、9 章（34 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
