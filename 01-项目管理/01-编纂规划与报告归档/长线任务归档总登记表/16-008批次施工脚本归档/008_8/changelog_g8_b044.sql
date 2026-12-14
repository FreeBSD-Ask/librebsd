INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b044：T311 V57 落账 8 题补限定，双指标达标',
       'V57 此前已按新风格改题，本轮仅对 8 条 8-9 字短题补限定至 13+ 字（V57-conv1.tsv），投影 的题 41/150=27.3%、8-12 字 88/150=58.7%（自 64.0% 降至 ≤60%）。title.ok 重签（sha d615d936→d2d8e56c）。第三十九件本卷全绿（余 C8b 属他线 V08）。approvals.tsv 行留合并者队列。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
