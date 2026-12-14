INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b036：T317 V11 补拟遍首批 10 题（ch1-2 维持项改写）',
       '对 V11 第 1—2 章仍维持旧题的 10 项全量改写为长题（如“成果判定的标准、程序与判定者”“续约与终止：评价体系的直接窗口”），候选落 title_candidate/V11-ch12b.tsv。全卷投影：的题 77.5%、8-12 字 77.9%（自 82.8% 下降），尾簇≤3、重名 0、C8c 0。余 88 项维持项待后续补拟。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
