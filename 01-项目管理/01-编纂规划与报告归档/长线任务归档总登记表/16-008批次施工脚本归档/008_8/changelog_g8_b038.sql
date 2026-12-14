INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b038：T317 V11 补拟遍余 68 题，8-12 字占比 58.8% 达标',
       '全部维持项改写完毕（title_candidate/V11-ch34b.tsv 340 行）。全卷投影：8-12 字 58.8%（≤60% 达标）；的题 78.9% 仍超，待再一轮去“的”改写（如 A的B→A：B 或并列/名词串，须防公式化）；尾簇≤3、重名 0。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
