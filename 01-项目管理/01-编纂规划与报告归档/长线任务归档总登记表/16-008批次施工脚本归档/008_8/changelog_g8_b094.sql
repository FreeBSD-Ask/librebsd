INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b094：T317 V69 长化轮 1—2（80 题）',
       '对 ≤9 字短题批量补限定。教训：仅“加长”不够——6→10 字仍落 8-12 计数带，必须直达 13+；首轮出现该问题后按“先验长度带再生成”重做（V69-len2）。当前投影 的题 42.0%、8-12 字 66.7%（自 74.3% 修正回落）；V69 还需约 36 题到 13+ 字。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
