INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b097：T317 V59 长化轮 1（46 题）',
       '对 ≤8 字短题补足至 13+（先验长度带）落 title_candidate/V59-len1.tsv。投影：的题 74.6%、8-12 字 81.2%（自 90.1% 下降）；尾簇“方法／依据”经 4 题改写消解。V59 收敛仍需多轮。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
