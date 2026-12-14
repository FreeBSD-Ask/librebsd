"""写 changelog：008-5 T318 填充 b035 V68 11.7.5（参与形态的类型学，11.7 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b035：V68 11.7.5 skeleton→filled（三轴类型学，11.7 章五节收口）"
CONTENT = (
    "008-5 第三十三例 T318。11.7.5「参与形态的类型学」（11.7 章收口节）：**复用 claim CL-RM-493998 免写库**（ref 10112 "
    "「FreeBSD has participated as a mentoring organization every year since GSoC began in 2005」逐字，D1 ref10112#0，L3）。"
    "三轴：连续性（连续/断续/两届）、主体身份（项目本体/基金会/基金会代管）、退出方式（明示/静默）；三家坐标两两不同——FreeBSD 连续-项目本体-静默、"
    "NetBSD 断续-基金会-静默（ref 10115 逐字）、OpenBSD 两届-基金会代管-明示（ref 11487 逐字＋ref 10126）。辨析：三轴相关但不构成决定链（连续不必定静默、"
    "代管不必定明示）；三轴可分离取值（连续-本体-明示之假想组合可行，因轴测不同层面）；类型学用途在比较刻度不在归类；**自反性交代**：三轴是研究者构造、"
    "三家从未自称此型，框外加、代价是简化（导师个人参与/社区争论被坐标抹去）；限度：样本仅三家、皆取公开面、述形态不评优劣。"
    "DOC_MINE ref10112#0 官方文档 L3。坑：块尾缺空行（D2 块形）补尾空行即消；CJK 1568 一次达线。门禁：V68.11.7.5 零 FAIL、subsection-design PASS 3、"
    "md-bold 0、outline-dup 无本节点。V68 skeleton 363→362；11.7 章五节全 filled。"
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