"""写 changelog：008-5 T318 填充 b069 V68 4.13.4（对勘两类文书逐条比措辞）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b069：V68 4.13.4 skeleton→filled（对勘方法：以事为单位比措辞）"
CONTENT = (
    "008-5 第六十八例 T318。4.13.4「对勘两类文书逐条比措辞」：复用 claim CL-RM-499854（ref 11524，学术记载 L4）免写库；三 `>` 引文逐字"
    "（10147 裁量句／11524“Only a late opaque poll…”／“I’m having a hard time to explain…”）。**方法**：以「事」为单位配对、措辞为对象；三例（分配：有权 vs 不透明＝互补非矛盾；落选者：官方无句＝制度沉默处；成效：数目 vs 过程）；"
    "守则四（不对称记事实／矛盾互补分开／情绪与陈述剥离／被动还原施事）；产出为对照表（一致/互补/矛盾三栏）。限度：三例非穷尽、社区自述限于可得博客、对勘判形不判是非。"
    "**坑**：补写段落两次引入 U+FFFD（“后��者”），当场修复并复扫为 0；CJK 1076→1228 四轮补段。门禁：V68.4.13.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 329→328。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-11"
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
