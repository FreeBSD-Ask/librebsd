INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b050：T317 V58 第 7 章 a 半 31 题五候选（93 行）',
       'V58 第 7 章 7.1—7.7 共 31 小节（7.1.1 起至 7.7.5 中已列者）候选落 title_candidate/V58-ch7a.tsv；尾簇“依据”×5／“评估”×4 经 4 题改写消解，重名 0、C8c 0。第 7 章 b 半（7.8—7.14）待拟。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
