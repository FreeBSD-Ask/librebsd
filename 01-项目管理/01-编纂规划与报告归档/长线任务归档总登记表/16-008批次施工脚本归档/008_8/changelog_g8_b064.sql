INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b064：T317 V59 收敛遍 2（44 题去“的”）',
       '44 题改写落 title_candidate/V59-conv2.tsv；投影 的题 87.5→77.2%、8-12 字 90.4→89.9%；尾簇“范围／定性／选择”经 3 题改写消解。V59 尚需多轮收敛后再落账。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
