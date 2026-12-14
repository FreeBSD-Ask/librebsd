INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b085：T317 V69 收敛遍 2c（20 题）——第 2 章收敛完',
       'V69 2.11—2.14（术语处理、译本成果、语言归档、播客影音）20 题全量重拟落 title_candidate/V69-conv2c.tsv：的题 83.3→80.8%、8-12 字 89.4→88.6%；尾簇“手册”经 1 题改写消解。V69 余 375 题。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
