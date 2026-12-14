INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b030：T304 旧卷映射对账（450 疑点 vs mapping.duckdb，不覆盖现归属）',
       '按章 slug 连接 mapping.duckdb：agree 38／disagree_decisive 91（≥80% 且 ≥3 行）／disagree_weak 58／no_mapping 263。mapping 自身 UNMAPPED 20923／PENDING 10127／DISPUTED 6434 未定过半；抽查反例：旧第15卷“BSD 许可证文本与法律分析”章被映到 V-071 §4.7 游戏主机 BSD 节（S-003626，该章行 UNMAPPED 20／PENDING 124／DISPUTED 16），语义可疑。故 target_uid 维持 provisional，对账 TSV 交 008-12／合并者按 mapping 定稿逐章裁。只读，无库写入。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
