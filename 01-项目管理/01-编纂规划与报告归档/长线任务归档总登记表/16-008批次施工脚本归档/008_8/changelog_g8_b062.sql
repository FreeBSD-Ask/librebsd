INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b062：T317 V59 第 9 章 58 题候选（174 行）——V59 候选全覆盖',
       'V59 第 9 章（自由观、免责、署名、商标、制度设计、著录口径）58 小节候选落 title_candidate/V59-ch9.tsv；尾簇“问题／争议”连锁超限经 4 题改写消解。V59 全卷 425 小节均有候选；投影 的题 87.8%、8-12 字 91.1%，待收敛遍后落账。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
