INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b029：T323 疑库辅助面核验（dg8 子集）全项自洽',
       'non_doubt_markers dg8 可归属 328（methodology 236／other 58／descriptive 26／citation 8）：327 在活表（resolved 324、reclassified 3、open 0），1 在归档表；与四态台账相交 9 条全部 CLOSE，无 RETAIN/REJECT 冲突；id 空档 0。doubts_archive dg8 子集 5（全 V-059 resolved）：0 在活表、0 在台账，真归档自洽。全库 1 252 条 marker/活表 id 重叠属同源设计，其中他组 61 条不代判。只读，无写入。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
