INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-08',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-08'),
       '008-8 g8-b012：T311 V06 第 1—2 章 50 题落账（49 改／1 维持），title.ok 重签',
       '按 2026-11-19 拟定面免批授权与 008-4 先例：title-design/V06.tsv 写回 50 题（49 改／1 维持），sha 8401629a→190d6891；approved/V06.title.ok 重签（approved_at 2026-12-08）。第三十九件 47 项 FAIL 0，V06 不再列 C8d／C8e 待重拟披露。approvals.tsv 行（title｜V06｜70｜190d6891…｜ykla｜2026-12-08｜retitle-V06-c1c2…）留合并者队列，未写共享文件。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
