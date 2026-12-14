INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b071：T317 V69 第 6 章 49 题候选（98 行）',
       'V69 第 6 章（镜像网络、协议配置、协调员、托管与 CDN、物质代价、规模变迁）49 小节候选落 title_candidate/V69-ch6.tsv（3 题微调）。尾簇≤3、重名 0、C8c 0。V69 余 3 章（186 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
