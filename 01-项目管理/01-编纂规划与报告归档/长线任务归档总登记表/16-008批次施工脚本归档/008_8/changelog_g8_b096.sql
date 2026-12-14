INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b096：T317 V59 收敛遍 3（29 题去“的”）',
       'V59 第 1—2 章 29 题去“的”改写落 title_candidate/V59-conv3.tsv：的题 77.9→71.5%；8-12 字 90.1% 仍高，V59 长化为主战场。尾簇≤3、重名 0。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
