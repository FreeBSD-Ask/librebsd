INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b056：T317 V59 第 3 章 50 题候选（150 行）',
       'V59 第 3 章（项目与基金会的许可政策、治理文本、三项目比较）50 小节候选落 title_candidate/V59-ch3.tsv；尾簇≤3、重名 0、C8c 0。V59 余 6 章（291 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
