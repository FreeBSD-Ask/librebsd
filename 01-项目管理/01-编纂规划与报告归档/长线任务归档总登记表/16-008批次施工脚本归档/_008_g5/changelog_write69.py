"""写 changelog：008-5 T318 填充 b064 V68 4.12.4（未通过率只能估不能数）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b064：V68 4.12.4 skeleton→filled（未通过率四义只一义可算）"
CONTENT = (
    "008-5 第六十三例 T318。4.12.4「未通过率只能估不能数」：复用 claim CL-RM-499295（ref 10029 统计页，官方文档 L3）＋CL-RM-499184 免写库；"
    "`>` 引文「92.91% overall success rate」逐字。**核心**：成功率无公式→按完成÷录取算得未通过约 7.1%；**未通过四义**分母各异（落选＝全部申请者不可算／录取后未完成＝7.1%／退出被移出原因不辨／组织层无明细），"
    "整体只能写「约 7.1%＋不可算部分」。**口径偏移**：官方分子只采录取后失败、分母只采录取→成功率天然偏高，回答的是「钱结出多少果」而非「来人多大比例成功」。估算精度因问题而异：聚合可估、个体不可估。"
    "**坑**：首稿引文用「...」拼接三段非连续文本（违逐字保真），改为单行连续句。限度：7.1% 依赖公式假设、量级说法无全量数据、逐组织明细未见。"
    "门禁：V68.4.12.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 334→333。"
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
