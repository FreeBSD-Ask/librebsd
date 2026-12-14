"""写 changelog：008-5 T318 填充 b031 V68 11.7.1（参与年限的三方对照）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b031：V68 11.7.1 skeleton→filled（参与年限三方对照，连续/断续/两届）"
CONTENT = (
    "008-5 第三十例 T318。V68 11.7 章首节。11.7.1「参与年限的三方对照」：**复用 claim CL-RM-493998 免写库**（ref 10112，FreeBSD GSoC 主页"
    "「every year since GSoC began in 2005」逐字，L3）；NetBSD 离散点引 CL-RM-499674（ref 10115，「In 2018 there were 9 project slots for "
    "The NetBSD Foundation.」逐字，L4）；OpenBSD 两届据 ref 10063/11487/11488 与 11.5 章。三型并列：FreeBSD 连续全勤／NetBSD 断续（离散可考）／"
    "OpenBSD 两届（有始有终）；三种参与观（通道化/机会化/试验化）；「年」为粗尺（组织入选年，非产出数），比较须同尺；年限只是形状、成色另论。"
    "DOC_MINE ref10112#0 官方文档 L3。坑：直角 2 弯化；CJK 1001 补两段达 1319。门禁：V68.11.7.1 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。"
    "V68 skeleton 366→365。"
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