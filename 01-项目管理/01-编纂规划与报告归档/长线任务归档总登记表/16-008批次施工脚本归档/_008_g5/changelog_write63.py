"""写 changelog：008-5 T318 填充 b058 V68 4.7.3（培训非强制只载于指南·订正）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b058：V68 4.7.3 skeleton→filled（订正：官方无培训环节，三页零命中）"
CONTENT = (
    "008-5 第五十七例 T318。4.7.3「培训非强制只载于指南」：复用 claim CL-RM-499579（ref 10359，官方文档 L3，D2）＋ref 10148 advice 句逐字。"
    "**0 信任订正 thesis**：设计判“培训由指南自述承担、非强制”，实测三页（10357 补取 12 588 字／10360 补取 6 932 字／10148 14 367 字）training／train／workshop／orientation 均零命中——"
    "官方文本无培训环节，连“培训”二字都不载；输入止于 advice（建议性咨询），导师上手靠自读指南＋组织自设流程＋个人经验。**辨**：指南实质内容可算读本，但文本非课程，环节须有流程节点与合规要求。"
    "**侧证**：Gentoo 案无人援引培训或指南条文——指南语气通篇 consider／may／try，无 must。**写库受锁未成**：acquire ok:false（他线活锁），未新建 claim，改复用 499579（纪律执行）。"
    "补组织层解释：导师非雇员、跨上百社区，无法统一培训。限度：三页非全站穷尽、限 2026 版、组织自办培训不在范围。门禁：V68.4.7.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 340→339。"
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
