"""写 changelog：008-5 T318 填充 b073 V68 4.9.3（志愿传统是社区挡箭牌）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b073：V68 4.9.3 skeleton→filled（志愿伦理既真且为盾）"
CONTENT = (
    "008-5 第七十二例 T318。4.9.3「志愿传统是社区挡箭牌」：复用 claim CL-RM-496840（ref 10998 捐赠页，官方文档 L3，D2）免写库；三 `>` 引文：10998 evidence 原文（“The OpenBSD Project is a volunteer-driven software group funded by donations.”）"
    "＋10126 分行原句（“It just doesn't have the benefit for\\nOpenBSD, especially\\nin light of…”如实保留换行）＋11524（“apply as an organization yourself”）。"
    "**三重分析**：志愿是真的（自我定位第一表述）、有效的盾（可挡程序批评）、有代价（以志愿拒一切批评则无改进）；合理与滥用之分＝批评要的是少留空白还是多雇人；「大家都是志愿者」把有权与无权装入同一身份。限度：10998 无 fulltext 以 evidence 为准、挡箭牌为分析性描述、只举数例。"
    "**坑**：10126 原句在 mbox 中分行，单行引文不可逐字，改三行引用。门禁：V68.4.9.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 325→324。"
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
