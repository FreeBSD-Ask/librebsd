INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b048：T317 V58 第 5 章 20 题五候选（60 行）',
       'V58 第 5 章 4 节×5 小节候选落 title_candidate/V58-ch5.tsv；尾簇“边界”→“划分”连锁超限经两次改题（5.3.1 定为“系统与用户双上下文的权限层级”）消解，全 ≤3；重名 0、C8c 0。V58 余 5 章（150 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
