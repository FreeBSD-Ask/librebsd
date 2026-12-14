INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b013：V06 骨架填充前置核查（34 skeleton 材料层盘点，不足 T318 维持）',
       'P1 前置核查：V06 树 71 件（34 skeleton／36 filled／1 总览）。小节级已判 claim 全卷仅 9 条，唯一 skeleton 宿主 3.3.2 的可用材料为 1 封短帖（CL-RM-033418）；V-006 卷级 93 条（supported 约 80）待 P1 triage。按 T318 严格判据无一节可 filled，34 节全维持 skeleton，0 块写入。记录落 03-原始史料库/06-考据记录/20261208_008-8-V06填充前置核查.md；下一步为 P1 triage 批＋T306 补证。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
