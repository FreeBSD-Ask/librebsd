INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b103：V59 整卷重设计启动，第 1 章 39 题全量新拟',
       '按“一次成型”判读，V59 第 1 章 39 题全部重新设计（5 候选×39=195 行落 V59-ch1r.tsv）。写前机器验证三约束：13+ 字 29/39、无 的 20/39、尾簇全≤3。余 8 章按同法推进。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
