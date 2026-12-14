"""写 changelog：008-5 T318 填充 b062 V68 4.12.2（退出者也没记录）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b062：V68 4.12.2 skeleton→filled（三类人合并沉默面）"
CONTENT = (
    "008-5 第六十一例 T318。4.12.2「退出者也没记录」：复用 claim CL-RM-499188（ref 10147 中期评审未过即移出，官方文档 L3）免写库；三处 `>` 引文逐字"
    "（“If a Participant is removed from the Program for any reason:”／“the Participant will no longer be eligible to receive stipends from Google;”／ref 10148“Org admins also help track down disappearing participants…”）。"
    "**三类合并**：未入选者／中途退出与被移出者／未完成者，档案待遇相同（零记录），区别只在零出现在哪个环节。**论**：移出只记停钱不记人；追查是 help 非程序、止于内部；接受可数而留下不可数，故录取数只量入口不量出口。"
    "辨：不是指责，档案只为成果立卷。限度：未完成者记录形态未逐一核、追查内部据一句、项目页未抽样。"
    "门坑：md-bold 无；直角 0；CJK 1169→1269 补一段；自造错字「提述」当场改正为「自述」。"
    "门禁：V68.4.12.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 336→335。"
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
