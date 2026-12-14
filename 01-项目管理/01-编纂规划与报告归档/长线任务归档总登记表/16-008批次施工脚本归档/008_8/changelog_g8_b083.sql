INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b083：T317 V69 收敛遍 2a（29 题）',
       'V69 第 2 章 2.1—2.5（多语种译本：语言分栏、日／中／韩译本）29 题全量重拟落 title_candidate/V69-conv2a.tsv：的题 90.3→86.5%、8-12 字 92.6→90.5%；尾簇≤3、重名 0。V69 余 424 题。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
