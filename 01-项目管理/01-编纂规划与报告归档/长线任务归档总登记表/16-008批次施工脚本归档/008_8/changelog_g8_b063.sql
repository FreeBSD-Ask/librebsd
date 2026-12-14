INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b063：T317 V59 收敛遍 1（20 题）',
       'V59 维持项改写首批 20 题落 title_candidate/V59-conv1.tsv；投影 的题 87.8→87.5%、8-12 字 91.1→90.4%，尾簇≤3。V59 共 343 维持项，需多轮收敛后再落账。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
