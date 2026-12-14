INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b093：T317 V69 收敛遍 9（41 题）',
       'V69 第 9 章（纪念、活动、逝者条目、馆藏、标识、站点史、数字遗产、年会）41 题全量重拟落 title_candidate/V69-conv9.tsv：的题 41.6→38.4%、8-12 字 68.4→66.7%；尾簇≤3、重名 0。V69 待长化轮（约 36 题需到 13+ 字）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
