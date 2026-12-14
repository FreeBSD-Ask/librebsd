INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b034：T317 V11 第 4 章 a 半 36 题五候选（180 行）',
       'V11 第 4 章 4.1—4.6 候选落 title_candidate/V11-ch4a.tsv；尾簇≤3、重名 0、C8c 0。四批联合投影 的题 77.5%、8-12 字 85.3%：部分维持无法使全卷收敛至 ≤60%，后续按 ykla 2026-11-19“全部重拟”令推进（ch4b 与 ch1—4 补拟）。未改 V11.tsv。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
