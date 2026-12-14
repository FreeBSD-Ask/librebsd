INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-11',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-11'),
       '008-8 g8-b109：V59 6.5—6.10 重设计净收 26 题（52 行）',
       '6.5—6.10（基金会治理、政策页与模板、贡献入口、法人结构、SPDX 体系、长期维护）28 题池经尾簇准入净收 26 题落 V59-ch6b.tsv。全卷投影：的题 64.5%、8-12 字 66.8%；尾簇≤3。第 6 章完成，余第 7—9 章（157 题）。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
