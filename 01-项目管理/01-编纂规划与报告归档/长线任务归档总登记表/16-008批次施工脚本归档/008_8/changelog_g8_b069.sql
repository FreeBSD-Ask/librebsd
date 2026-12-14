INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b069：T317 V69 第 4 章 35 题候选（70 行）',
       'V69 第 4 章（ftp 档案站、源码新闻组、网页仓库、镜像、光盘发行、工具归档）35 小节候选落 title_candidate/V69-ch4.tsv（4 题微调）。尾簇≤3、重名 0、C8c 0。V69 余 5 章（271 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
