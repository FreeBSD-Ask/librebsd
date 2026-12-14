"""写 changelog：008-5 T318 填充 b087 V68 4.8.4（组织用点子接住资历动机）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b087：V68 4.8.4 skeleton→filled（不筛动机只筛产出）"
CONTENT = (
    "008-5 第八十六例 T318。4.8.4「组织用点子接住资历动机」：复用 claim CL-RM-494018（ref 10342，官方文档 L3，D2）免写库；三处 `>` 引文逐字核于 evidence 原文"
    "（“The ideas page is the most important part of the organization application.”／“write a project proposal based on ideas the organization has suggested”／"
    "“These are only suggestions: copy/pasting the text in your proposal doesn't guarantee we will acccept it.”原页拼写照录）。**结构**：点子给题（一次写出可复用）＋导师投入（逐人不可复用）；"
    "不筛动机只筛产出，避开不可观测的动机审查；私利与公益同向；失败存在而接住率不可测。限度三：官方自评非实测、导师投入无统计、成效无数据。"
    "门禁：V68.4.8.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 311→310。"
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
