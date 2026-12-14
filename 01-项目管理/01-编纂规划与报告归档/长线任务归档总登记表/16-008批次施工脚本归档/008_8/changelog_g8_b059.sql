INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b059：T317 V59 第 6 章 48 题候选（144 行）',
       'V59 第 6 章（权属、转让与 CLAD、法人结构、SPDX 标识）48 小节候选落 title_candidate/V59-ch6.tsv；尾簇≤3、重名 0、C8c 0。V59 余 3 章（157 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
