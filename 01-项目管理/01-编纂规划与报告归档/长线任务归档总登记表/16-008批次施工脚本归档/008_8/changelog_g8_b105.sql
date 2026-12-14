INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b105：V59 第 3 章全量新拟净收 35 题（70 行）',
       '第 3 章（项目与基金会许可政策、治理文本、三项目比较）50 题候选，经尾簇准入（每尾簇 ≤3）净收 35 题落 V59-ch3r.tsv。全卷投影：的题 63.5%、8-12 字 68.5%；尾簇≤3、重名 0。余 6 章（291 题）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
