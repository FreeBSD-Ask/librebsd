INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-07',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-07'),
       '008-8 g8-b011：T317 V06 第 2 章 30 题五候选（150 行），全卷待重拟面清尽',
       'V06 第 3 章已于 2026-11-25 按新标准改题落账（18 改／2 留），无需重做；本批设计第 2 章 30 小节×5 候选落 title_candidate/V06-ch2.tsv。全卷投影（50 题代入 70 题）：的题 52.9%、8—12 字 42.9%、尾簇超限 0（流程×3／分工×3 在限内）、重名 0、C8c 0。未改 V06.tsv，待 ykla 批准后 T311 落账。同卷域其余七卷经第三十九件披露均已达 C8d/C8e 目标，不在重拟清单。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
