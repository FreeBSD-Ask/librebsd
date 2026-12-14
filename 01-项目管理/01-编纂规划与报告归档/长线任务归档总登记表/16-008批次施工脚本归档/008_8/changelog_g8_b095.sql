INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b095：T317 V69 长化轮 3（44 题），V69 双指标达标',
       '对 8-10 字短题补限定至 13+（先验长度带再生成），落 title_candidate/V69-len3.tsv。投影：的题 249/526=47.3%、8-12 字 315/526=59.9%，均 ≤60% 达标；尾簇≤3、重名 0。V69 收敛完成，待重批。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
