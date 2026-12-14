"""写 changelog：008-5 T318 填充 b033 V68 11.7.3（名额规模的差异幅度）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b033：V68 11.7.3 skeleton→filled（名额规模幅度：5／9／20 约四倍）"
CONTENT = (
    "008-5 第三十一例 T318。11.7.3「名额规模的差异幅度」：**复用 claim CL-RM-494127 免写库**（ref 10376 FreeBSD Wiki SummerOfCode2005，"
    "「20 students generously funded by Google」逐字，official_doc→官方文档，D2 型仅条目无 fulltext）。正文另引 ref 10035（2008 年 "
    "「down to the 21 students selected for funding by Google.」逐字，L3）与 ref 10115（2018 年「In 2018 there were 9 project slots for "
    "The NetBSD Foundation.」逐字，L4）。三方名额：OpenBSD 两届各 5（ref10063/11487）、NetBSD 9、FreeBSD 20 上下，跨度约四倍。辨析：名额的"
    "「下限」由 Google 底线撑、项目只在基准线上浮动；名额与导师储备耦合（分配权在 Google、承载力在项目）；名额数≠成色，单年截面≠全期均值；"
    "年／名／额三维各有其尺不可换算（年限长≠名额多、名额多≠质量高、粗率乘积不足替代逐维比较）。DOC_MINE ref10376#url 官方文档 L3。"
    "坑：原括号占位改述（页内实列 19 名）；直角 4 弯化；CJK 1134→1186→1231 两段补足。门禁：V68.11.7.3 零 D2/D3/D6 FAIL、subsection-design "
    "PASS 3、md-bold 0 违规、outline-dup 无本节点、baseline 一致。V68 skeleton 365→364。"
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