"""写 changelog：008-5 T318 填充 b083 V68 4.11.3（同语种导师能补非母语）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b083：V68 4.11.3 skeleton→filled（补偿是可能非事实）"
CONTENT = (
    "008-5 第八十二例 T318。4.11.3「同语种导师能补非母语」：复用 claim CL-RM-499786（ref 11517，学术记载 L2）免写库；`>` 引文逐字。"
    "**需求**：日本调查三因（语言居首、时区、本地机会）。**补偿三面**：语言／时区与习俗／母语社区路径。**制度面**：导师由组织自定故不禁止，但无语言支持角色、无双语通道、无母语评审——允许的闲事而非设计的通道。"
    "**实例薄**：NetBSD 2018 双导师（10115）仅互补形迹，未言语言分工。**辨误**：差在表达非能力，补偿把两者分开；统一英语＝普遍门槛，同语种＝偶然例外。限度三：无直接案例、11517 为摘录、补偿效果不可分离。"
    "坑：U+FFFD 1 处当场清零。门禁：V68.4.11.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 315→314。"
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
