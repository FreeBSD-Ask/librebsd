INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b074：T317 V69 第 9 章 62 题候选（124 行）＋补漏，V69 候选全覆盖',
       'V69 第 9 章 62 小节候选落 title_candidate/V69-ch9.tsv；并补 V69.1.12.7（非核心角色的记名限度）漏项。全卷 526 小节均有候选；投影 的题 96.6%、8-12 字 95.6%，待多轮收敛后重批。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
