INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b102：T317 V59 尾轮净收 3 题；判读转整卷全量设计',
       '两池（具体结尾词 40 候选、尾簇优先 12 候选）经三约束（≥13 字、无 的、尾簇≤3）自动准入仅净收 3 题（V59-len6/len7）。投影 的题 63.1%、8-12 字 70.4%。判读：增量式改写已枯竭，V59 收敛应改为整卷 425 题从零全量设计（一次成型）而非逐轮修补。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
