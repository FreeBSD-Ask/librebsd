INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b090：T317 V69 收敛遍 6（49 题）',
       'V69 第 6 章（镜像网络、协议、协调员、托管与 CDN、物质代价、规模变迁）49 题全量重拟落 title_candidate/V69-conv6.tsv：的题 59.9→53.2%、8-12 字 77.9→75.7%；尾簇“并列”经 1 题改写消解。V69 余 185 题＋长化轮。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
