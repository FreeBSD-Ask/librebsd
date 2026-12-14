"""写 changelog：008-5 T318 填充 b029 V68 11.6.4（经费条件的成文边界）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b029：V68 11.6.4 skeleton→filled（经费条件的成文边界，负结果）"
CONTENT = (
    "008-5 第二十八例 T318。11.6.4「经费条件的成文边界」：为 ref 10063 activities 页登记 claim CL-RM-499810＋EV-SUP-005748"
    "（「During 2014 the Foundation paid out $129,000 to support its activities.」逐字；脚本另断言原页无「不改变项目治理」类条件，负结果坐实）。"
    "DOC_MINE ref10063#0 学术记载 L4；正文 `>` 引 2014 财务句＋2014 公告 usual disclaimer（doing anything with GSOC does *not* guarantee…，ref 11487，均逐字）。"
    "论经费条件的成文边界实为「不存在成文条件」：activities 页账本式支出记载、无资助附加条款；参与公告只涉成果归属不及经费治理；"
    "经费为「用途性、无条件」，故不侵蚀项目自决；「不成文非疏漏」——写条件须外置裁断者，反悖自决，惯例即可；0 信任边界「未见成文≈绝无任何约定」。"
    "**坑**：md-bold FAIL 3（的**支出事实**等左缺空格）；我的正则修左侧时误给闭合 ** 前加空格致加粗失效，二次正则修正；直角 4 弯化；CJK 1026 补两段达 1301。锁 release not_owner→abort 清。"
    "门禁：V68.11.6.4 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 368→367。"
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