INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-07',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-07'),
       '008-8 g8-b008：T325 组内对账四判据全 PASS；reviewer_b 归一 2348 行',
       '组输出库六表 2895 行：行数守恒（slot 2348＝五批合计、review 371＝309 CLOSE＋62 RETAIN）、主键唯一、六向孤儿 0、dup_claim_quote 0（唯一同 quote_hash 对系 EV-SUP-000680 供两 claim 共用，可解释）。ykla 2026-12-07 废除第二人工裁定落地：slot_assignment_g8 全量 reviewer_b machine-pending-human→second-human-waived-20261207（同 008-9 g9-b011 口径），guard-path 写前后 PASS。出 wave1/008-8-T325组内对账报告-20261207.md；未闭项 T317/T311、T304—T310、VOL_KW 校准、LOCATOR_GAP 85 交接 008-12。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
