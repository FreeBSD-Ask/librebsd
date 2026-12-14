"""写 changelog：008-5 T318 填充 b082 V68 4.11.2（评分表外的语言加权）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b082：V68 4.11.2 skeleton→filled（语言隐性加权；日本调查旁证）"
CONTENT = (
    "008-5 第八十一例 T318。4.11.2「评分表外的语言加权」：复用 claim CL-RM-499786（ref 11517 LEWIS J 2008 日本社区调查，学术记载 L2，D1 ref11517#0）免写库；`>` 引文逐字"
    "（“many Japanese users and developers have poor English skills and therefore prefer to communicate in Japanese”）。**评分表无一格计语言**（规则负结果），语言却渗入每一格→隐性加权；"
    "明门槛（条款，可准备）与暗加权（偏好，不可应对）之别；母语者隐性红利；日本调查 83.3% 自评英语不佳为独立旁证（非 GSoC 调查）。两误读辨析：清晰有价值≠不该明示；偏差谈系统平均≠个人必输。"
    "**坑**：初稿误写作者 KASHIMA H 等（未核即写），当场查库改正为 LEWIS J；L2 纪律串按项目既有格式改正；supplement 注 LERWIS 拼写当场改正。门禁：V68.4.11.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 316→315。"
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
