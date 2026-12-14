INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b086：T317 V69 收敛遍 3a（34 题）',
       'V69 第 3 章 3.1—3.6（第七版 uucp、UTZoo 存档、缺陷组、FreeBSD／NetBSD／OpenBSD／DragonFly 列表体系）34 题全量重拟落 title_candidate/V69-conv3a.tsv：的题 80.8→77.0%、8-12 字 88.6→85.9%；尾簇“归档／渠道”经 2 题改写消解。V69 余 341 题。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
