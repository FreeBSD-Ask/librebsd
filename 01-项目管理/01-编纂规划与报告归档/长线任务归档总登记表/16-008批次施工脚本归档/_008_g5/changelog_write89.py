"""写 changelog：008-5 T318 填充 b084 V68 4.11.4（规模估计只能靠个案）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b084：V68 4.11.4 skeleton→filled（只能立区间，两端可排除）"
CONTENT = (
    "008-5 第八十三例 T318。4.11.4「规模估计只能靠个案」：复用 claim CL-RM-499187（ref 10029，官方文档 L3，D2）免写库；`>` 引文逐字。"
    "**量不出之因**：需评审记录（含写作质量与结果）或分组比较（同等技术、不同英语），两类皆不公开；统计页不按语言/国别分组。**替代估计各有问题**：国别分布（英语能力≠国籍）、自述（沉默者不在样本）、个案（难分语言与技术）。"
    "**能立的只是区间**：大于零（Weidman 观察＋日本调查旁证）、小于一（有非母语者成功、规则同一）。未实施之法：同一提案双语双稿比对（近实验，可分离语言效应）。**不可估不妨批评**：明暗之别、补偿有限已足为改进之由；亦不能断言可忽略（两端同受限）。"
    "门禁：V68.4.11.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 314→313。"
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
