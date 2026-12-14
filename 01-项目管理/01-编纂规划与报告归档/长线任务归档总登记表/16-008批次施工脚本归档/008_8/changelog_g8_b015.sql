INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b015：T307 补块 2 条 ROW_MINE 落 V06 1.2.2／1.2.3，fill_link_g8 建表',
       'outline_writer 写入（批 t307-g8-b001-20261208，--labels rule）：pk 94413（CL-RM-030818，Charles LaBrec 提交 RCS make）→1.2.2 第 3 块；pk 86880（CL-RM-013848，cpio 磁带与 bcpio）→1.2.3 第 3 块。块级幂等扫描 13 锚 0 重复；六门禁（md-bold-spacing／md-quote-glyphs／anchor-pair-order／outline-dup／outline-landing 19 项／disk-terminology）全 PASS。T313：fill_link_g8 建表（复合唯一 target_uid,block_no）2 行，guard-path 写前后 PASS（7 表 2 976 行）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
