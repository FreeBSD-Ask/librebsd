"""写 changelog：008-5 T318 填充 b068 V68 4.13.3（双方都为引入新人）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b068：V68 4.13.3 skeleton→filled（共同前提、手段三面之争）"
CONTENT = (
    "008-5 第六十七例 T318。4.13.3「双方都为引入新人」：复用 claim CL-RM-496921（ref 10148，官方文档 L3）＋ref 11524 两句免写库；目标句与批评侧引文逐字"
    "（“Help open source projects identify and bring in new developers.”／“planing to be involved with gentoo in the future”／“two of our students expressed they intend to contribute to imapfw…”）。"
    "**共同前提**：新人该来（官方目标、批评者气愤点、NetBSD 欢迎辞一致）。**手段��面**：按技术选 vs 按留存选（落选学生仍愿贡献之讽刺）、谁来评（终审归管理员）、成功怎么算（只数留下者 vs 也数被筛掉者）。"
    "两手段各有理据→实为「为谁办」之争（为学生还是为组织）。辨：同前提≠同手段，手段好坏以证据判（Gentoo 案有具体依据）。三方利益非零和但名额分配有零和成分。"
    "**坑**：写入时 U+FFFD 损坏 5 处（“没留���”“结��”），当场全部清零并复扫为 0；CJK 1105→1250 补段。门禁：V68.4.13.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 330→329。"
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
