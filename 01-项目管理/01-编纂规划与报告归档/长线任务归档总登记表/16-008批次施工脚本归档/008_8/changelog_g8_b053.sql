INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b053：V58 收敛并落账 250 题（双指标达标，第三十九件 FAIL 0）',
       '第 9 章 14 题候选＋去“的”收敛 30 题后，V58 全卷投影 的题 155/270=57.4%、8-12 字 152/270=56.3%，均 ≤60% 达标。apply_v58_t311.py 写回 250 题（243 改／7 维持；第 1 章 2026-11-25 已改不重做），title.ok 重签（sha 8f0504b5→127fe33e）。落账后第三十九件抓 B2 两题日期起首（4.5.1、9.2.3 改题末括注）与 D3 2.3 节极差（2.3.3、2.3.4 补长），修正后 47 项 FAIL 0。approvals.tsv 行留合并者队列。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
