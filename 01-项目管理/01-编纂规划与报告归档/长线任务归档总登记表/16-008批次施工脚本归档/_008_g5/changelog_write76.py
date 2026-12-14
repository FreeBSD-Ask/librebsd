"""写 changelog：008-5 T318 填充 b071 V68 4.9.1（津贴与志愿动机并存）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b071：V68 4.9.1 skeleton→filled（半付费结构：学生津贴、导师志愿）"
CONTENT = (
    "008-5 第七十例 T318。4.9.1「津贴与志愿动机并存」：复用 claim CL-RM-496913（ref 10291，官方文档 L3，D2）免写库；三处引文分别核于 10148 全文与 496913／494016 的 evidence 原文，均逐字"
    "（“A cash stipend from Google allowed students to focus…”／“Participants are independent developers receiving a stipend, not Google employees…”／“Mentors are people from the community who volunteer…”）。"
    "**结构**：津贴＝买下专注（非象征奖励）；FAQ 明定 stipend 非 salary；导师纯志愿 → **半付费结构**（学生有偿、导师志愿）＝并存之直接证据；动机三层（经济／发展／兴趣）；按购买力平价分档（1500–3300）见生活支持定位而非劳动对价。"
    "冲突担忧：合理处（确为动机之一）与夸大处（不排除兴趣、导师仍志愿）；身份（协议定）≠动机（个人定）。限度：两处官方原文出自无 fulltext 之 ref，以 evidence 原文为准；量化待入库；不评优劣。"
    "门禁：V68.4.9.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 327→326。"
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
