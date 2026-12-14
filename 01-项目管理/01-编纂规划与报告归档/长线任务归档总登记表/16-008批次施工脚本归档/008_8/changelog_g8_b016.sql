INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b016：T307 补块批2 三条 ROW_MINE（V06 2.4.1／2.4.2／2.4.4）',
       'outline_writer 写入（批 t307-g8-b002-20261208，--labels rule）：pk 86517（CL-RM-013778，1982 冬季会预告与征稿）→2.4.1 第 4 块；pk 92475（CL-RM-024808，盐湖城 1984 议程）→2.4.2 第 1 块；pk 5767（CL-RM-011668，L2，USENIX 与 UniForum 同城）→2.4.4 第 3 块。扫描 21 锚 0 重复；六门禁（md-bold-spacing／引号／锚配对／重复锚／落地 19 项／磁盘术语）全 PASS。fill_link_g8 累计 5 行；guard-path 写前后 PASS（7 表 2 979 行）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
