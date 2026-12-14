INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b110：T317 V59 第 7 章重设计净收 54 题（108 行）',
       '第 7 章（商业利用、闭源分发、采用案例、AGPL、云端定性、零回馈、规模估算）55 题池经尾簇准入净收 54 题落 V59-ch7r.tsv。全卷投影：的题 64.9%、8-12 字 66.8%；尾簇≤3。余第 8、9 章（102 题）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
