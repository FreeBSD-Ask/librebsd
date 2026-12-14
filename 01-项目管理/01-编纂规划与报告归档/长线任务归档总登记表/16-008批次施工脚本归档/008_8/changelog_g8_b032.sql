INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b032：T317 V11 第 2 章 36 题五候选（180 行）',
       'V11 第 2 章 6 节×6 小节候选落 title_candidate/V11-ch2.tsv。联合投影（第 1—2 章代入）尾簇全 ≤3、重名 0、C8c 0；的题 81.9%、8—12 字 86.3% 仍高，因第 3、4 章未改，属逐章收敛中间态。第 1 章同步微调 3 题（保密边界→保密要求、推断边界→推断限度、断代边界→断代范围）以消解“边界”尾簇×5。未改 V11.tsv。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
