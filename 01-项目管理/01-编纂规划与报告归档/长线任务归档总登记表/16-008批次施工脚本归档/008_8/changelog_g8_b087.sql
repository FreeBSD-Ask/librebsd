INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b087：T317 V69 收敛遍 3b（36 题）——第 3 章收敛完',
       'V69 3.7—3.12（列表礼仪、语言组、存档与邮长、审核与版务）36 题全量重拟落 title_candidate/V69-conv3b.tsv：的题 77.0→72.1%、8-12 字 85.9→83.1%；尾簇“手册”经 1 题改写消解。V69 余 305 题。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
