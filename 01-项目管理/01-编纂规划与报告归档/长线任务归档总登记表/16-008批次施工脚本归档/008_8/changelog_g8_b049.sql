INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b049：T317 V58 第 6 章 20 题五候选（60 行）',
       'V58 第 6 章 4 节×5 小节候选落 title_candidate/V58-ch6.tsv；尾簇“边界”×5 经 6.3.4 改“接口分界”、6.4.4 改“商业取舍”消解，全≤3；重名 0、C8c 0。V58 余 4 章（130 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
