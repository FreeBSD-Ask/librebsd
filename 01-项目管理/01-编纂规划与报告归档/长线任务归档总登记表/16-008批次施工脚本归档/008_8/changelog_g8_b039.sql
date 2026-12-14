INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b039：T317 V11 收敛，的题与 8-12 字占比双 59.8% 达标',
       '去“的”轮 40 题（V11-ch14c）＋收尾微调 10 题（V11-ch14d）：A的B 改并列或主副题、短题补限定。全卷 204 题投影：的题 122/204=59.8%、8-12 字 122/204=59.8%，均 ≤60% 达标；尾簇≤3、重名 0、C8c 0。V11 可呈批（T311）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
