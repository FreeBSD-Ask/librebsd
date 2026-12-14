"""写 changelog：008-5 T318 填充 b089 V68 4.8.5（镀金之说不能推及全体；4.8 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b089：V68 4.8.5 skeleton→filled（批评分层：存在/主导/排挤；4.8 章收口）"
CONTENT = (
    "008-5 第八十八例 T318。4.8.5「镀金之说不能推及全体」（4.8 章收口）：复用 claim CL-RM-499974（ref 11538 摘要，L3）免写库；`>` 引文逐字。"
    "**分层**：存在（有据，可批评）／主导（未测）／排挤（未证）；「未必」二字既不支持全体镀金也不支持全体奉献。**参与者三类**（求经验/解技术问题/回馈），且动机为过程非标签。"
    "**原则**：动机可批评，产出须验收（以心度行不可取）。反向亦不成立：不推及全体≠不批评。限度：仅摘要、「多样性」系归纳、不评具体人。"
    "门禁：V68.4.8.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 309→308；**4.8 章五节（除 4.8.3 待）**。"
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
