INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b073：T317 V69 第 8 章 55 题候选（110 行）',
       'V69 第 8 章 55 小节候选落 title_candidate/V69-ch8.tsv（2 题微调）。尾簇≤3、重名 0、C8c 0。V69 余第 9 章（62 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
