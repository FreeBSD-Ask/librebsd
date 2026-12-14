INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b028：T307 补块批14 收尾（2.4.4 封顶第 12 块），可写补充候选清尽',
       'tech-kern pk 232172（Travis H. 回述在 Usenix Security 追问 Crispin StackGuard 为何不用处理器栈帧保护与备用栈）→2.4.4 第 12 块（block_no≤12 上限，该小节封顶）。fill_link_g8 累计 36 行，check_fill_link_order.py 全量比对 bad 0；guard-path 写前后 PASS（7 表 3 010 行）。T307 补块战役收尾：共 14 批 34 块（4 个邮件库），其余候选或无所属 filled 宿主或源库无先例不再写。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
