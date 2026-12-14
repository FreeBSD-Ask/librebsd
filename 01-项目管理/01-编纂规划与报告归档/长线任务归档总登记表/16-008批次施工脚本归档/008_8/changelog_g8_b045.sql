INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b045：T317 V58 第 2 章 30 题五候选（150 行）',
       'V58（macOS 历史）第 2 章 6 节×5 小节候选落 title_candidate/V58-ch2.tsv：以 13+ 长题与专名直题为主（如“Mach 调度与 BSD 语义的职责划分”“Yellow Box 与 Blue Box 的双层折中”）。批内尾簇≤3、重名 0、C8c 0。V58 余 8 章（220 小节）待拟。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
