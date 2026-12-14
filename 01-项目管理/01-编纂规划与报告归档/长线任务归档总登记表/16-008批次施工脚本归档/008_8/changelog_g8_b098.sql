INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b098：T317 V59 长化轮 2＋主副题转换 110 题，的题 55.8% 达标',
       'V59-len2.tsv（26 题长化）、V59-conv4.tsv（70 题 A的B→A：B）、V59-conv5.tsv（40 题）。投影：的题 237/425=55.8%（≤60% 达标）、8-12 字 79.5%（尚差约 83 题到 13+）；尾簇经多轮改写清零、重名 0。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
