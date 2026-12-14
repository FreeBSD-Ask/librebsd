"""写 changelog：008-5 T318 填充 b003 V68 11.2.2（新源登记 ref11484，S1-S5）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b003：V68 11.2.2 skeleton→filled（systembsd 垫片属性，新源登记 ref11484）"
CONTENT = (
    "008-5 第三例 T318 填充，首次「新源登记」路径。11.2.2「systembsd 的垫片属性」：S2 联网取 openbsd-misc 2014-07-01 "
    "Ian Sutton 本人自述（marc.info），登记 ref 11484 进 references_fulltext（两坑：①references 是 view（SELECT * FROM "
    "reference），INSERT 须写基表 reference——DuckDB 2.0.1 对 INSERT INTO 保留字/view 表名均报 not a table；②fulltext.id "
    "格式 FT-NULL-<refid>）＋raw_source SRC-ref:11484（academic_work、first_hand=True、text_hash=sha256(content)）；"
    "S3 登记 claim CL-RM-499694 + EV-SUP-005659（学生自述垫片定位→L4）；S4 填 11.2.2（status filled，1212 CJK 串写＋"
    "2 段邮件原句〔垫片定义＋ports 常规审查无特殊待遇〕＋DOC_MINE D1 块 ref11484#0）；S5 台账（exceptions V68.11.2.2 "
    "open→supplemented＋supplement 1 行）。坑：末块须补尾空行 \\n\\n（否则 D2 块形不合规）。门禁：supplement-chain "
    "11.2.2 零 FAIL（全局 567 系他线既有）、outline-dup/anchor-pair-order/subsection-design 3/3 PASS、md 门禁清。"
    "V68 skeleton 393→392。**证明余 392 节「联网补源→两库登记→claim→填充」全链可行**。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-09"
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