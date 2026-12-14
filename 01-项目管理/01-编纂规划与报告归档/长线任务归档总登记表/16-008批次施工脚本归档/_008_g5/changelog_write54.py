"""写 changelog：008-5 T318 填充 b049 V68 4.5.4（个案暴露的是终审无制衡）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b049：V68 4.5.4 skeleton→filled（定性为结构性无制衡，非误判）"
CONTENT = (
    "008-5 第四十八例 T318。4.5.4「个案暴露的是终审无制衡」：复用 ref 11524／claim CL-RM-499854；三 `>` 引文逐字。"
    "**排除误判两读**：①「判断失误」——管理员自陈「far from easy」（深思）；②「事后知错」——回信维护己见，导师记「honest response」（坚持于后）。"
    "误判＝不想如此而如此，本案＝想如此而如此。**结构性证据**：换人照样能做（定案权集一身／无规程／评分可弃／无申诉四条皆制度层）；参与者预感成真而无人能阻。"
    "**三层制衡皆空**：对上无纠正、对下无救济、对内无复核。辨误：无制衡≠必有滥权（风险结构判断非品格指控）。对策：补制衡（书面依据/计票公开/反馈复核入口）非判准些。"
    "与 4.3.4 分工：4.3.4 论无程序，本节论无制衡之结构性。限度：片段证词、无跨组织比较、限 2026 版。门禁：V68.4.5.4 零 FAIL、subsection-design PASS 3、md-bold 0。"
    "V68 skeleton 349→348。"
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
