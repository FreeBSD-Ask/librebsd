"""写 changelog：008-5 T318 填充 b019 V68 11.4.4（档案拾遗的操作次序）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b019：V68 11.4.4 skeleton→filled（档案拾遗的操作次序，Melange 归档逐年逐项目）"
CONTENT = (
    "008-5 第十八例 T318。11.4.4「档案拾遗的操作次序」：论拾遗以 Melange 年度归档与项目新闻站为主源、逐年逐项目检索。"
    "复用 ref 10123（Melange 2015 OpenBSD 项目页 kristaba，Leo Grange Cirrus KMS，claim CL-RM-499723＋EV-SUP-005687，"
    "academic_work→学术记载 D1 块 ref10123#0）作拾遗范例：逐行引「Implement KMS driver for Cirrus cards / by / Leo Grange / for / "
    "The OpenBSD Foundation」＋DRM/KMS 技术定位句，证 Melange 归档是项目明细主源（activities 页 ref 10063 只记人数不列项目）。"
    "次序三步：锁年份→组织页→逐项目页登记；边界：越靠后 Melange 停更、改项目新闻站。"
    "**坑**：第 2 引文初把原文分行「by/Leo/for/...」合成单句，非逐字（quote in ft=False），改为分行逐字 blockquote 方合规；"
    "DOC_MINE 块须 5 行（末留空行）；块批次号初误写 b017 改 b019。**门禁**：11.4.4 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。"
    "锁被他会话持有（not_owner），不强释放。V68 skeleton 378→377。"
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