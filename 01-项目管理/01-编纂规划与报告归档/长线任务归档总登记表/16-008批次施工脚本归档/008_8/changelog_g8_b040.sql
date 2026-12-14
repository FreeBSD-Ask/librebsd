INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b040：T311 V11 落账 204 题（150 改／54 维持），第三十九件 FAIL 0',
       'apply_v11_t311.py 汇总 10 个候选文件的选中题写回 V11.tsv；title.ok 重签（sha 7bebd84a→254ae824→8a36c974）。首轮第三十九件 C7 撞禁词“谱系”（V11.3.6.1），经 V11-ch3c 补批改“承包商队伍的专业构成与来源”后复跑 FAIL 0。approvals.tsv 行（V06、V11）留合并者队列。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
