INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b092：T317 V69 收敛遍 8（47 题）',
       'V69 第 8 章（媒体、百科、博客、平台与公众记忆）47 题全量重拟落 title_candidate/V69-conv8.tsv：的题 45.8→41.6%、8-12 字 69.4→68.4%；尾簇“节点”经 1 题改写消解。V69 余第 9 章（62）＋长化轮。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
