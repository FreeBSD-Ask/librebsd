INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b076：T311 V69（13 改）与 V71（0 改）落账；dg8 八卷全部落账过',
       'V69：apply_v69_t311.py 写回 13 改／513 维持，title.ok 重签（sha cb6bb9bd→bc79e66b）。V71：225 题全维持，台账哈希未变（48dab3e9），title.ok 无需重签。第三十九件 47 项 FAIL 0。V69／V71 的 C8d／C8e 收敛余量已披露，另轮推进。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
