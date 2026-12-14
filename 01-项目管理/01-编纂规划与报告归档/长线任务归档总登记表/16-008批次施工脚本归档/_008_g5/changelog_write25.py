"""写 changelog：008-5 T318 填充 b020 V68 11.4.5（归属存疑的标注规程，A4 编号）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b020：V68 11.4.5 skeleton→filled（归属存疑的标注规程，A4 编号不并入确定序列）"
CONTENT = (
    "008-5 第十九例 T318。11.4.5「归属存疑的标注规程」：立「A4 编号标注、不并入确定序列」规程。"
    "复用 ref 10125（Melange 2015 OpenBSD 组织页 Projects 段，claim CL-RM-499761＋EV-SUP-005713，academic_work→学术记载 D1 块 ref10125#0）："
    "该页列 5 个录取项目，仅 Cirrus KMS、ARM SD/MMC 两项有独立项目页可逐字坐实→并入 P 序列（P1/P2）；"
    "余 3 项（Asynchronous USB Transfers、Automating Module Porting、Improving USB userland tools）仅有项目名缺学生明细→按 A4 编号单列（A4-1/2/3）。"
    "两套编号并行不交叉，A4 可随拾遗升级或标缺载但始终留痕；另辨 A4（项目在、归属未定）与缺载（连名都没）之别。"
    "引文逐字「Asynchronous USB Transfers from Userland」「Automating Module Porting」两条项目名。"
    "**坑**：锁被 008-6-g6-b048 占用达 9 分钟，probe tag=null 但 acquire 仍 held_by（读/写锁时序差），poll 等释放后 acquire ok 方写；release 时又被另一会话持有→not_owner 不 --force。"
    "**门禁**：11.4.5 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 377→376。"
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