INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b070：T317 V69 第 5 章 36 题候选（72 行）',
       'V69 第 5 章（磁带发行底本、首张光盘、商业合作、公司合并、盒装与零售、随刊光盘、藏品疑点）36 小节候选落 title_candidate/V69-ch5.tsv（3 题微调）。尾簇≤3、重名 0、C8c 0。V69 余 4 章（235 小节）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
