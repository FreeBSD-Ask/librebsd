INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b041：T317 V33 第 1 章 54 题五候选（270 行）',
       'V33（开源运动对自由软件运动的遮蔽与文化挪用）第 1 章 9 节×6 小节候选落 title_candidate/V33-ch1.tsv；批内尾簇≤3、重名 0、C8c 0。第 2、3 章（各 18）待拟。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
