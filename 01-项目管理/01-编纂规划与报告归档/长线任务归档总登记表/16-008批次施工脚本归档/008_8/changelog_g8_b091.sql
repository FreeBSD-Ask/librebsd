INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b091：T317 V69 收敛遍 7（68 题）',
       'V69 第 7 章（书目、教材、BSD 专刊、wiki 门户、自出版、出版线）68 题全量重拟落 title_candidate/V69-conv7.tsv：的题 53.2→45.8%、8-12 字 75.7→69.4%；尾簇“分工／出版”经 2 题改写消解。V69 余 117 题＋长化轮（约 50 题）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
