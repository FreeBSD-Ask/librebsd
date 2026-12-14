INSERT INTO entries
SELECT (SELECT coalesce(max(id),0)+1 FROM entries),
       '2026-12-09',
       (SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date='2026-12-09'),
       '008-8 g8-b075：T317 V71 全卷 225 题候选（450 行），dg8 八卷候选覆盖 100%',
       'V71（BSD 的隐性遗产与不可见性）第 1—5 章共 225 小节候选分五件落 title_candidate/V71-ch{1..5}.tsv。尾簇≤3、重名 0、C8c 0。至此 dg8 八卷（V06／V11／V33／V57／V58／V59／V69／V71）全部有候选。余多轮收敛与 V69／V71 落账。',
       strftime(now(), '%Y-%m-%d %H:%M:%S.%f+08');
