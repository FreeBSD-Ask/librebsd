INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b106：V59 第 4 章全量新拟净收 27 题（54 行）',
       '第 4 章（OSI 定义、DFSG、Jacobsen 案）39 题候选经尾簇准入净收 27 题落 V59-ch4r.tsv。投影维持 的题 63.5%、8-12 字 68.5%：换入者多为 8-12 字的“的”题，同类替换不改变计数。判读：后续新拟应优先保证 13+ 字，再处理“的”。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
