INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-07',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-07'),
       '008-8 g8-b007：T320 双库互指 90 行落 doubt_claim_link_g8（RETAIN→同卷 claim）',
       '移植 008-9 t320_link.py 并修两处：SS 卷归属改用 05-卷册大纲/映射/targets.tsv 的 vol_no（g9 的 V-<SS后缀> 分支恒失效）；关键词源改 ASCII 内容词（≥4，含 doubt_text 抽取）＋年份＋停用词表＋精度闸（命中≥2 或单词长≥6），因 doubt_keywords 多为状态标注截断短语。结果 88 keyword_time（29 疑点，confidence 0.42—0.76）＋2 显式 claim_id（0.95：d2904→CL-RM-096954、d2905→CL-RM-079557）。校验：孤儿疑点 0／孤儿 claim 0／无复核行 0／卷失配 0；guard-path 写前后 PASS（2805→2895 行）。CL-1-00588 属 V-013 域外不写，留 008-12。claimaudit link 仍为骨架。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
