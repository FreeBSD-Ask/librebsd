"""写 changelog：008-5 T318 填充 b047 V68 4.5.2（评分第一也照样落选）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b047：V68 4.5.2 skeleton→filled（评分位置不足恃，但作对照系不可替代）"
CONTENT = (
    "008-5 第四十六例 T318。4.5.2「评分第一也照样落选」：复用 ref 11524／claim CL-RM-499854 免写库；`>` 引文逐字"
    "（「I’m not crying because we didn’t get a slot. I regret… As mentors, we obeyed all the requests from the org admins in due time.」）。"
    "**事实**：三个最佳项目中两个属 imapfw（4.14／4.0），全落——三分之二最佳项目被拒；导师守程序而一无所得。**位置不足恃之因**：位置只在「以评分为据」时生效，依据一换即降为记录。"
    "**三重损失**：信息价值（名次与结果相关性切断）／可主张性（无申诉，位置非权利）／公信力（对外难解释）。**方法论要点**：评分虽不能定结果，作对照系不可替代——无此分则「第一落选」无从证明。"
    "**辨误**：GSoC 有择优成分而择优非承诺；勿把「有评分」读成「按评分」。限度：单案、3 佳系当事导师自评、三分之二不外推。"
    "门禁：V68.4.5.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 351→350。"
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
