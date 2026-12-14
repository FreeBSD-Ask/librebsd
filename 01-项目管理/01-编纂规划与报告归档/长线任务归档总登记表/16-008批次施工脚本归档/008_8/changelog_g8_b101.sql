INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b101：T317 V59 合并轮（净收 6 题）',
       '30 题候选按“整题无 的且 ≥13 字且尾簇≤3”自动准入，仅 6 题入 V59-len5.tsv：多数因尾簇已满 3 被滤。投影：的题 62.8%、8-12 字 71.1%；尾簇全≤3。瓶颈已从长度转为尾簇上限，后续需先分散尾簇再长化。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
