INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b072：T317 V69 第 7 章 68 题候选（136 行）',
       'V69 第 7 章（书目、教材、BSD 专刊、wiki 门户、自出版、编者与出版线）68 小节候选落 title_candidate/V69-ch7.tsv（3 题微调）。尾簇≤3、重名 0、C8c 0。V69 余 2 章（118 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
