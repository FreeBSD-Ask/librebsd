INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b080：V71 收敛达标并落账（60.0%／58.7%，第三十九件 FAIL 0）',
       'V71 收敛遍 4（第 4—5 章 85 题）与遍 5（长化 33 题）后，全卷投影 的题 60.0%、8-12 字 58.7% 双达标；apply_v71_t311.py 写回 225 题（多轮合计 169＋10＋7 改），title.ok 重签（sha 48dab3e9→71a52644）。落账后第三十九件抓 B1（10 题含“如何”）与 C8b（差异／理由／路径／限度四簇），逐一改写后 47 项 FAIL 0。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
