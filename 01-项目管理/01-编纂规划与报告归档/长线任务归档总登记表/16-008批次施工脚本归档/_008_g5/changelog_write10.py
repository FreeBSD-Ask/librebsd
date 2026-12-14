"""写 changelog：008-5 T318 填充 b004 V68 11.2.3（复用 ref11484 quote2，S1-S5）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b004：V68 11.2.3 skeleton→filled（不进基本系统自述，复用 ref11484 quote2）"
CONTENT = (
    "008-5 第四例 T318 填充，首次「同源不同块复用」。11.2.3「不进基本系统的自述」：复用 ref 11484（同 11.2.2 源），"
    "本批取其 quote2（\"my code will still have to stand up to the usual caliber openbsd ports are subject to, "
    "there are no special guarantees because i am a gsoc student\"）；DOC_MINE 锚用 ref11484#1（避与 11.2.2 的 #0 同锚，"
    "D2 不校验 block_index 存在、仅校验格式）。S3 登记 claim CL-RM-499697 + EV-SUP-005662（499695/6 被他线并发占用，"
    "动态号避开）；S4 填 11.2.3（status filled，1233 CJK 串写 7 段＋1 段 quote2＋DOC_MINE ref11484#1；正文点明 undeadly "
    "更直接表述存目待核，未引未核源）；S5 台账（exceptions V68.11.2.3 open→supplemented＋supplement 1 行）。"
    "坑：CJK 不够须补段＋末块须补尾空行 \\n\\n。门禁：supplement-chain 11.2.3 零 FAIL（全局 569，其中 +2 系他线新增、"
    "非本批；第68卷 11.2.x 全零 FAIL）、outline-dup（11.2.2#0/11.2.3#1 不同锚无重复）/anchor-pair/subsection-design "
    "3/3 PASS、md 清。V68 skeleton 392→391。**同源多节复用路径已证（同 ref 不同 quote/块索引）**。"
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