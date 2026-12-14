INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b054：T317 V59 第 1 章 39 题候选（117 行）',
       'V59（BSD 许可证与法律）第 1 章 8 节共 39 小节候选落 title_candidate/V59-ch1.tsv；尾簇“之别／性质”连锁超限经 5 题改写（如“许可与转让：权利两层”“免责段位置决定读法”）消解，重名 0、C8c 0。V59 余 8 章（386 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
