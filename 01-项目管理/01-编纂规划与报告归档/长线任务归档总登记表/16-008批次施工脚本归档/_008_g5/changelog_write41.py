"""写 changelog：008-5 T318 填充 b036 V68 11.8.1（官方名单的记录状态）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b036：V68 11.8.1 skeleton→filled（官方名单三层颗粒，项目名只在首层为空）"
CONTENT = (
    "008-5 第三十五例 T318。11.8.1「官方名单的记录状态」：**复用 claim CL-RM-499186 免写库**（ref 10191 GSoC Past Programs，"
    "「2016 Program 1032 projects were completed with 178 open source organizations.」逐字，D1 ref10191#0，L3）。"
    "**分层订正 thesis**：名单非“只留年份规模”一句可尽——年表层（10191）每行只有年／项目数／组织数，全文无 OpenBSD／FreeBSD／NetBSD 字样（编程断言为零），"
    "且可读年份自 2016 起（两届在表外）；组织页层（ref 10125，2015 基金会）有组织名/ISC/GSoC 页址＋五项项目题、无学生名；项目页层（ref 10123）才有描述与"
    "「by Leo Grange」署名。故“项目名为空”仅对首层成立。三层颗粒差异源于用途（统计／招募／存档核验）；查档须逐层下钻，否则只看年表会误断“2016 年后无 OpenBSD”。"
    "2015 三层俱在、2014 缺层（只余基金会文字）——不对称是“归档缺层”非“未参与”。限度三：年表只读到 2016—2025（更早或另页未取全）、早年 Melange 未必归档、"
    "文本层看不到交互检索列。DOC_MINE ref10191#0 官方文档 L3。坑：块尾缺空行补；CJK 1421 一次达线。门禁：V68.11.8.1 零 FAIL（D4 ref11106+ 重复登记为他线问题）、"
    "subsection-design PASS 3、md-bold 0、outline-dup 无本节点。V68 skeleton 362→361。"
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