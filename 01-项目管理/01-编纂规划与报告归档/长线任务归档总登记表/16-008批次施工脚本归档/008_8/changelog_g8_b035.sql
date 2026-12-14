INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b035：T317 V11 第 4 章 b 半 36 题五候选（180 行）——V11 全卷候选齐',
       '4.7—4.12 候选落 title_candidate/V11-ch4b.tsv；全卷 204 小节均有 5 候选。投影：的题 77.0%、8-12 字 82.8%，尾簇≤3、重名 0、C8c 0。C8d/C8e 收敛需补拟遍（对维持项全量改写），已登记待续。未改 V11.tsv。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
