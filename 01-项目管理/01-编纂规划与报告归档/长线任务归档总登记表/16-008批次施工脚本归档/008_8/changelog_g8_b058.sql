INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b058：T317 V59 第 5 章 47 题候选（141 行）',
       'V59 第 5 章（许可兼容：Expat／X11／CDDL／MPL／APSL／组合发行）47 小节候选落 title_candidate/V59-ch5.tsv；尾簇≤3、重名 0、C8c 0。V59 余 4 章（205 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
