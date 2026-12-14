"""写 changelog：008-5 卷级结案＋T324 交验收。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 卷级结案＋T324 交验收（ykla 定按卷级结案，fill 小节留待 claim→小节路由）"
CONTENT = (
    "ykla 2026-12-08 选定『按卷级结案』。008-5 的 3 679 claim 经 T301 judge 判为卷级证据基座（V- 3599/SS- 80 低置信 REROUTE/"
    "6 QUALIFIED 卷级）；无小节级合格 claim，fill 管线（T307/T308/T313/T318）不逐小节硬填（硬填 0.3 低置信/卷级 target=造假），"
    "以卷级证据基座交付；T320 双库互指 0。交付面：T301 精判 3679/T302 四态 324+T306 取证/T303 对账（MATCH 3503/QUOTE 36(34 distinct) 零伪造错源/"
    "LOCATOR 141）/T304 链路/T314·T325 四判据/T319 疑库×全文/T323 疑库辅助/T317·T311 改题 1950 小节/台账 R1-R92+组库 5 表。"
    "T324 交 ykla 验收；fill 小节级（T318）留待 claim→小节 路由升级后另批。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-08"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        dup = con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone()
        if dup:
            print("already id=", dup[0]); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("attempt", attempt, repr(e)[:100]); time.sleep(2)