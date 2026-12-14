INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b026：T307 补块批12 跨三库三条 ROW_MINE（tech-kern／freebsd-advocacy／freebsd-fs）',
       'outline_writer 每库一跑：pk 210812（tech-kern，John Kohl 自述其 LFS 三级存储论文为 1993 冬季 USENIX 且未获后续）→2.4.5；pk 828185（freebsd-advocacy，FreeBSD BoF 场地认领）→2.4.4；pk 1213379（freebsd-fs，FreeNIX 2002 征稿截止提醒）→2.4.1。fill_link_g8 累计 32 行；guard-path 写前后 PASS（7 表 3 006 行）。教训：block_no 是文件内块序（含 DOC_MINE），首插 tech-kern 块误记 3 撞唯一约束后更正为 4。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
