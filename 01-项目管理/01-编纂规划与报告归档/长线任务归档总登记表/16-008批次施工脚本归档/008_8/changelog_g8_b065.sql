INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b065：T311 V59 落账 425 题（140 改／285 维持），第三十九件 FAIL 0',
       'V59 候选全覆盖后首批落账：apply_v59_t311.py 写回 425 题（140 改／285 维持），title.ok 重签（sha 1a76e205→9360f2c8）。落账后第三十九件抓 B1 三题“如何”式收尾（2.8.5、2.9.3、3.4.5），改名词短语后 47 项 FAIL 0。当前 的题 77.9%、8-12 字约 90%，余量已在 title.ok note 披露，后续另轮收敛。approvals.tsv 行留合并者队列。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
