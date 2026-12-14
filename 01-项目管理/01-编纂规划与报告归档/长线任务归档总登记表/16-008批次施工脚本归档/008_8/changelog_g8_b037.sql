INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b037：T317 V11 补拟遍第 3 章 20 题',
       '对 V11 第 3 章 20 项维持题全量改写为长题，候选落 title_candidate/V11-ch3b.tsv。全卷投影：的题 77.9%、8-12 字 69.6%（自 77.9% 续降）；尾簇≤3、重名 0。余 68 维持项待补拟。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
