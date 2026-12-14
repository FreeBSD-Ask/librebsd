INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b068：T317 V69 第 3 章 70 题候选（140 行）',
       'V69 第 3 章（第七版通信工具、新闻组存档、邮长与版务管理）70 小节候选落 title_candidate/V69-ch3.tsv（5 题微调）。尾簇≤3、重名 0、C8c 0。V69 余 6 章（306 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
