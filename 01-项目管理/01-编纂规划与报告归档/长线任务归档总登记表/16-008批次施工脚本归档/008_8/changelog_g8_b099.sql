INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b099：T317 V59 长化轮 3（净收 14 题）',
       '按“先验长度带＋尾簇逐行准入”重做 V59 长化：18 题候选仅 14 题同时满足 ≥13 字与尾簇≤3，净收入 V59-len3.tsv；其余 4 题与 5 个尾簇冲突者不入。投影：的题 58.8%、8-12 字 76.2%；尾簇全≤3、重名 0。经验：CJK 题长须逐字计数，目标 13 时按 14 设计。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
