INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b067：T317 V69 第 2 章 78 题候选（156 行）',
       'V69 第 2 章（多语种译本：日／中／韩／俄／德／法，译者社群，同步机制，播客影音）78 小节候选落 title_candidate/V69-ch2.tsv（7 题微调）。尾簇≤3、重名 0、C8c 0。V69 余 7 章（376 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
