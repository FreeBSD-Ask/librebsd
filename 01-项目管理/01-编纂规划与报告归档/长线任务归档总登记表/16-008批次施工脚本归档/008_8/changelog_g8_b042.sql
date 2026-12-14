INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b042：T317 V33 第 2—3 章 36 题＋补拟 16 题（V33 候选全覆盖）',
       'V33 全卷 90 小节均有 5 候选（title_candidate/V33-ch23.tsv 180 行、V33-conv.tsv 48 行）。投影：的题 77.8%、8-12 字 61.1%；尾簇≤3、重名 0。待再一轮去“的”后呈批。未改 V33.tsv。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
