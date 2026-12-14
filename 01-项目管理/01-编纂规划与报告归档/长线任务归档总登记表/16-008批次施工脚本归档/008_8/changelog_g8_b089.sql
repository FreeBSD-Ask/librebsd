INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-10',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-10'),
       '008-8 g8-b089：T317 V69 收敛遍 5（36 题），“的题”59.9% 达标',
       'V69 第 5 章（光盘发行史：磁带底本、首盘、商业合作、合并、盒装渠道、随刊光盘、藏品疑点）36 题全量重拟；另将“未获”尾簇 9 题、缺载等 4 题改用待考／缺载／无一手等异形，并存版本 2 处去“的”。投影：的题 315/526=59.9%（≤60% 达标）、8-12 字 410/526=77.9%（仍需长化约 95 题）；尾簇≤3、重名 0。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
