INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b084：T317 V69 收敛遍 2b（29 题）',
       'V69 第 2 章 2.6—2.10（俄／德／法译本、中文社区、译者门槛、同步机制）29 题全量重拟落 title_candidate/V69-conv2b.tsv：的题 86.5→83.3%、8-12 字 90.5→89.4%；尾簇“名录”经 1 题改写消解。V69 余 395 题。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
