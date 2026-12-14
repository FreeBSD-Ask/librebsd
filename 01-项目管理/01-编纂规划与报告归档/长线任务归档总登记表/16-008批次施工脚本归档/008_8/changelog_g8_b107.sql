INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b107：V59 第 5 章全量新拟净收 38 题（76 行）',
       '第 5 章（许可兼容：Expat／X11／CDDL／MPL／APSL／组合发行）46 题候选经尾簇准入净收 38 题落 V59-ch5r.tsv。全卷投影：的题 63.1%、8-12 字 67.5%；尾簇≤3。余 4 章（199 题）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
