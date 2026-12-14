"""写 changelog：008-5 T318 填充 b053 V68 4.6.3（声明把双方定成非隶属）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b053：V68 4.6.3 skeleton→filled（非隶属的三义拆解与资源流程之分）"
CONTENT = (
    "008-5 第五十二例 T318。4.6.3「声明把双方定成非隶属」：复用 claim CL-RM-499878 ＋ ref 10147 规则句，不写库。"
    "**隶属三义**：法人隶属／雇佣隶属／治理隶属；声明所否定者主要是成果归属上的支配（“成果不随钱走”）。"
    "**关系结构**：参与经 Google 申请流程节点（引 ref 11487“you will be able to find us in Google's Summer of Code Application process.”逐字）；"
    "规则禁“Falsely representing themselves as an employee of Google or an Organization”（ref 10147 逐字）→ 三者分立。**非隶属三处**：法人／成果／责任；"
    "**关键区分**：非隶属≠无关系（资金、名额、时间表、评审规则来自 Google）；亦否“伞形外包”读法。限度：声明无“非隶属”字样（系推断）、只核 2026 版、"
    "Organization Agreement 未取。门禁：V68.4.6.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 345→344。"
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
