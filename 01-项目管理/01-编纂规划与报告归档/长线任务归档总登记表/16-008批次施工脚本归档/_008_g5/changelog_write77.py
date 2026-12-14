"""写 changelog：008-5 T318 填充 b072 V68 4.9.2（报酬影响缺纵向证据）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b072：V68 4.9.2 skeleton→filled（纵向证据缺，两论同为无据）"
CONTENT = (
    "008-5 第七十一例 T318。4.9.2「报酬影响缺纵向证据」：复用 claim CL-RM-496921（ref 10148，官方文档 L3）免写库；两 `>` 引文逐字"
    "（“Many past GSoC contributors continue to be involved…”／“will continue to actively contribute…”）。"
    "**检验要件**：同批人前后比较＋对照组＋控制变量，缺一则只能算相关。**为何缺**：数据不公开（沉默面）、追踪难（散布上百社区身份多变）、无利益方动力。"
    "**两论皆无据**：“毁了”、“无害”同样站不住；只有存在性证明（有人留下亦有例）。**理论辨析**：支持条件型津贴未必挤出内在动机，但须实证；“后续投入”口径本身亦不定。限度：库内判断、引文系自述、理论不构结论。"
    "门禁：V68.4.9.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 326→325。"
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
