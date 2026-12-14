INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b066：T317 V69 第 1 章首批 72 题候选（144 行）',
       'V69（传播载体与公众记忆，526 小节）第 1 章 12 节共 72 小节候选落 title_candidate/V69-ch1a.tsv（少数微调 4 题，余维持原题待后续收敛）。尾簇≤3、重名 0、C8c 0。V69 余 8 章（454 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
