"""写 changelog：008-5 T318 填充 b078 V68 4.10.3（未过条目归档无从核起）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b078：V68 4.10.3 skeleton→filled（年度明细待核；无从核起≠不存在）"
CONTENT = (
    "008-5 第七十七例 T318。4.10.3「未过条目归档无从核起」：复用 claim CL-RM-499569（ref 10147，官方文档 L3）免写库；两 `>` 引文逐字（10147 accepted 句／10191 2016 年行）。"
    "**三个官方面皆不载失败条目**（规则／统计／归档年表）。**0 信任**：thesis 记「2016、2017 入口返回 No results found」，本批归档站网络不可达（curl 空响应、WebFetch 超时）无法复验→标〔待核〕，只复述设计所记不断言。"
    "**无从核起≠不存在**（亦不宜写「曾在」）；补方法辨析：复验须固定访问方式、Wayback 须注存档日期（旧有今无＝删／旧无今有＝增／皆无才谈从未公开）。限度四：未复验、年份未取全、明细须逐条核、访问参数未复现。"
    "坑：U+FFFD 3 处当场清零；CJK 914→1202 三轮补段。门禁：V68.4.10.3 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 320→319。"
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
