INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b027：T307 补块批13 跨三库三条 ROW_MINE；fill_link 全量比对 bad 0',
       'outline_writer 每库一跑：pk 1213271（freebsd-fs，Robert Watson 推荐 Seltzer USENIX 2000 日志化与软更新论文）→2.4.5 第 5 块；pk 1496181（freebsd-net，ALTQ/CBQ 移植用户态 ppp 快照）→2.4.2 第 9 块；pk 2601639（freebsd-stable，OS QA 志愿者无人应募）→2.4.4 第 11 块。新增校验器 check_fill_link_order.py：fill_link_g8 35 行与树内块序全量比对 bad 0，并修正 2.4.2 六行早前按“本库锚计数”所致的 off-by-2（block_no 应取文件内全部块序）。guard-path 写前后 PASS（7 表 3 009 行）。注意 block_no≤12：2.4.4 已 11，仅余 1。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
