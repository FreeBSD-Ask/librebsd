INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-07',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-07'),
       '008-8 g8-b010：T317 首批样本 V06 第 1 章 20 题五候选（100 行）',
       '八卷 title-design 台账实为早已批准落盘（勘误：先前按三位卷名查错，正确为 V06.tsv 两位名）。本批按 2026-11-19 全量重拟令对 V06 第 1 章 20 小节各拟 5 候选（五维 T/C/S/D/R），四式优先（主副题 11／直接名词串与并列 9），落 title_candidate/V06-ch1.tsv。投影（代入全卷 70 题）：的题 55.7%、8—12 字 58.6%、尾簇超限 0、重名 0、C8c 超限 0。未改 V06.tsv，待 ykla 批准后 T311 落账。第三十九件复跑 47 项 FAIL 0；第四十一件仅他线披露。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
