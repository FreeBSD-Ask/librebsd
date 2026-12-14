INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b055：T317 V59 第 2 章 45 题候选（135 行）',
       'V59 第 2 章（条款文本演变：广告条、背书条、弃权、SPDX 残留）45 小节候选落 title_candidate/V59-ch2.tsv；尾簇“依据／后果”经 2 题改写消解，重名 0、C8c 0。V59 余 7 章（341 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
