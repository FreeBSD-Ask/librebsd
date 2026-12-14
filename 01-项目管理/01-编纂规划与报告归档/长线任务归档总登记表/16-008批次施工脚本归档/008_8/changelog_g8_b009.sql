INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-07',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-07'),
       '008-8 g8-b009：T302 补批 79 条 dg8 卷题名疑点落 doubt_review_008_g8',
       'b001（4 旧卷 slug）与 b002（非卷 open 强词）之外的残量：按卷题名（新旧题名变体）匹配未复核疑点，只按卷题名、不按章节内容关键词（如“第29章-darpa的选择”不算 V-011）。79 行：CLOSE 74（resolved）＋RETAIN 5（reclassified_* 转层未解）；分卷 V33 19／V58 6／V69 41／V71 13。疑点复核累计 450 行／450 distinct；guard-path 写前后 PASS（总行数 2895→2974）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
