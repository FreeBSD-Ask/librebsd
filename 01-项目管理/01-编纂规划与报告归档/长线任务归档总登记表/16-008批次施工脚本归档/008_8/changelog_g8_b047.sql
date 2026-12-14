INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b047：T317 V58 第 4 章 40 题五候选（120 行）',
       'V58 第 4 章 8 节×5 小节候选落 title_candidate/V58-ch4.tsv；尾簇“待核”×4 经 1 题改“存疑”消解，重名 0、C8c 0。V58 余 6 章（170 小节）待拟。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
