INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b043：T311 V33 落账 90 题（89 改／1 维持），双 60.0% 达标',
       '去“的”轮（20 题）＋长度微调（4 题）后 V33 投影 的题 54/90=60.0%、8-12 字 54/90=60.0%，均 ≤60% 达标；apply_v33_t311.py 写回，title.ok 重签（sha 8ac9315c→6d3f1922）。落账后第三十九件 B1 判 V33.2.1.3 动词起首，经改“双许可先声：研究轨与商用轨”修正；本卷全绿（余 C8b 两项属他线 V08／V18）。approvals.tsv 行留合并者队列。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
