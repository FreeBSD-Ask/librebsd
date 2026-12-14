"""写 changelog：008-5 T318 填充 b067 V68 4.13.2（三分社区回应没有文本）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b067：V68 4.13.2 skeleton→filled（社区有记录有欢迎辞、无统一回应）"
CONTENT = (
    "008-5 第六十六例 T318。4.13.2「三分社区回应没有文本」：复用 claim CL-RM-499674（ref 10115，学术记载 L4）免写库；两 `>` 引文取 ref 10113（NetBSD Wiki）逐字"
    "（参与年份表句分行“Code\\nprograms”如实保留／“If you are willing and able to contribute in a constructive manner, you are welcome.”）。"
    "**证**：10113 年份表 2005-2013、2016-2025，**2014-2015 空缺恰为 OpenBSD 两届**；Why GSoC Matters 系官方自述非社区声音。**结论修正**：非“社区无文本”而是“文本类型不对”；三分法缺可分之文本；"
    "原因四（社区复数／批评分散／成本高／部分无对立面）；实证须换方法（列表统计、访谈）本批未做。**说明**：10113 无 raw_source 与 claim，只能正文引用不能作 DOC_MINE 源。"
    "**坑**：我写入时一处 U+FFFD 损坏（3 个）当场清零；引文跨行“Code\\nprograms”单行不可逐字，改双行；md-bold 左缺空格；CJK 1146→1207 三次补段。"
    "门禁：V68.4.13.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 331→330。"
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
