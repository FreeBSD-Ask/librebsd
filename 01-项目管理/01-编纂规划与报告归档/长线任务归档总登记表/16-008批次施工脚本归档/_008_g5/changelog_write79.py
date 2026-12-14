"""写 changelog：008-5 T318 填充 b074 V68 4.9.4（三档工期二〇二二年起即有）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b074：V68 4.9.4 skeleton→filled（三档 2022 起；争议焦点系负结果）"
CONTENT = (
    "008-5 第七十三例 T318。4.9.4「三档工期二〇二二年起即有」：复用 claim CL-RM-496928（ref 10148，官方文档 L3）免写库；两 `>` 引文逐字"
    "（“Since 2022 there is increased flexibility in the timeline for projects.”／“…selected as a small (90 hour), medium (175 hour) or large (350 hour) project.”）。"
    "**事实**：三档 90／175／350 小时自 2022 起；标准期 12 周（中、大）／8 周（小）可延长；与 2022 年开放口径同轮。**与津贴**：按档分级，激励结构与参与机会扩展并存，原文只给数额不言动机。"
    "**争议焦点＝负结果**：库内未见针对三档的批评文本，只可记“未见”不可记“曾有”。限度：联网面未逐站搜、档位津贴数未全核、2022 前工期未展开。门禁：V68.4.9.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 324→323。"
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
