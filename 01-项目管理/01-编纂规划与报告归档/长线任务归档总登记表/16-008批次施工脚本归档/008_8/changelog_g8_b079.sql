INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b079：T317 V71 收敛遍 3（第 3 章 60 题）',
       'V71 第 3 章 60 题全量重拟落 title_candidate/V71-conv3.tsv：的题 85.3→70.2%、8-12 字 71.6→70.7%；尾簇≤3、重名 0。V71 余 85 题（第 4、5 章及回访）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
