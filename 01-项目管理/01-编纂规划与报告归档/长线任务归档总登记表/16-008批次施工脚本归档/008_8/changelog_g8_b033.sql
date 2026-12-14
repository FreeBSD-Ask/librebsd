INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b033：T317 V11 第 3 章 54 题五候选（270 行）',
       'V11 第 3 章 9 节×6 小节候选落 title_candidate/V11-ch3.tsv。三章联合投影：尾簇全≤3（“分布”×4 经 3.3.6／3.8.6 改题消解）、重名 0、C8c 0。的题 79.9%、8-12 字 85.8% 仍高，待第 4 章（72）改毕收敛。未改 V11.tsv。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
