"""写 changelog：008-5 T318 填充 b046 V68 4.5.1（迟来投票一次翻全盘）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b046：V68 4.5.1 skeleton→filled（翻盘细部三条件：后发／无刻／无界）"
CONTENT = (
    "008-5 第四十五例 T318。4.5.1「迟来投票一次翻全盘」：复用 ref 11524／claim CL-RM-499854 免写库；五 `>` 引文逐字。"
    "与 4.2.2 分工：4.2.2 立「先例」之制度意义，本节讲个案细部。**四维**：时点（4/3 评分→4/13 得 5 席→4/20 截止前一天投票）、"
    "形式（「No need to rank them, just the 5 you prefer.」→无刻度名单对可比较名次）、范围（六争五只该决定末位，却未设边界而覆盖全部候选）、"
    "效应（3 佳占 2 全落，被推翻的是「以评分为序」原则本身）。**三条件**：后发、无刻、无界，缺一则翻盘难成。限度：单一视角、"
    "票数与计票不可得（「覆盖全部」系据结果反推）、主观意图不可辨。门禁：V68.4.5.1 零 FAIL、subsection-design PASS 3、md-bold 0。"
    "V68 skeleton 352→351。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-10"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already"); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("retry", repr(e)[:80]); time.sleep(2)
