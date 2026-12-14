INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b088：T317 V69 收敛遍 4（35 题）',
       'V69 第 4 章（ftp、源码新闻组、cgit、镜像、光盘发行、工具归档）35 题全量重拟落 title_candidate/V69-conv4.tsv：的题 72.1→66.2%、8-12 字 83.1→80.0%；尾簇≤3、重名 0。V69 余 270 题。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
