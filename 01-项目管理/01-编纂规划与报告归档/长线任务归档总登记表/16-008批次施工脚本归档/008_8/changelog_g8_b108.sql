INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b108：V59 第 6 章前半（6.1—6.4）净收 17 题',
       '6.1—6.4（权利归属、多人改写、贡献许可与 CLA、法人代签）20 题池经尾簇准入净收 17 题落 V59-ch6r.tsv（尾簇“考察”经改“适用情形”消解）。全卷投影：的题 63.8%、8-12 字 66.6%；尾簇≤3、重名 0。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
