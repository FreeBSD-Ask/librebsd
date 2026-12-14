INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b046：T317 V58 第 3 章 30 题五候选（90 行），两章尾簇超限清零',
       'V58 第 3 章 6 节×5 小节候选落 title_candidate/V58-ch3.tsv；对第 2、3 章 8 题改写消解尾簇“检索面／范围／边界／口径”各 ×4 超限。两章联合：尾簇全≤3、重名 0、C8c 0。V58 余 7 章（190 小节）待拟。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
