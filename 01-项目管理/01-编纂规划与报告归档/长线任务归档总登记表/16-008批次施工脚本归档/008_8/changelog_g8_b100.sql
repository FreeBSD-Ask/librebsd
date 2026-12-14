INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b100：T317 V59 长化轮 4（净收 23 题）',
       '30 题候选池经“≥13 字且尾簇≤3”自动准入，净收 23 题落 V59-len4.tsv。投影：的题 63.8%、8-12 字 71.5%（自 76.2% 降）；尾簇全≤3。口径教训：C8d 计“含 的的题数”，多 的题仅去其一不改变计数，后续应整题重写为无 的形态。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
