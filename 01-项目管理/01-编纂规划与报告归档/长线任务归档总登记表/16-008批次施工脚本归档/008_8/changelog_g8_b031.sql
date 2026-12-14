INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b031：T317 V11 第 1 章 42 题五候选（210 行）；勘误八卷全部待重拟',
       'V11 第 1 章 7 节×6 小节，四式优先（主副题／并列／直接名词串），候选落 title_candidate/V11-ch1.tsv。批内尾簇≤3、重名 0、C8c 0、长度 8—15。全卷投影（仅第 1 章代入）：的题 88.2%、8—12 字 91.7%——余章未改，属逐章收敛的正常中间态。勘误：八卷实测 C8d 84.5%—96.4%、C8e 64.0%—98.0% 均超 ≤60% 目标，先前“其余七卷已达标”的判断系误读门禁披露清单（清单混含达标与待重拟），任务书与样本文件均已更正。未改 V11.tsv。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
