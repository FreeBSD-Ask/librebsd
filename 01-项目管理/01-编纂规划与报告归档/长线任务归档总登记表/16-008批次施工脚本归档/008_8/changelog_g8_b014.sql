INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b014：V-006 卷级 89 条 claim P1 triage（7 skeleton 得 11 候选）',
       '逐条读文归节：3.1.x 5、3.2.5 1、3.3.x 5（7 个 skeleton 共 11 条，均 1—3 条/节，不足 T318）；filled 小节补充候选 64（2.4 会议 39、2.5 礼节与标准 14、2.2 区域协会 5、1.1 建制 3、1.2 软件流通 3）；不入纲 14。结果表 specs/008-claim-doubt-evidence-base/wave1/008-8-V06-P1triage-20261208.tsv，汇总入考据记录 §六。全部维持 skeleton，0 块写入；T306 以本表为认领清单。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
