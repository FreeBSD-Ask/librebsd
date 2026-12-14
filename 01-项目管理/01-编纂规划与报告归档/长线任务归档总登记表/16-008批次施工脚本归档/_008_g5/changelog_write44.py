"""写 changelog：008-5 T318 填充 b039 V68 11.8.4（文献缺口的处置顺序）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b039：V68 11.8.4 skeleton→filled（缺口处置五步与留痕三件）"
CONTENT = (
    "008-5 第三十八例 T318。11.8.4「文献缺口的处置顺序」：**复用 claim CL-RM-499703 免写库**（ref 10063，负结果范例：2013／2012 条目未列 GSoC、"
    "并自标「本批未取全不作否定性定论」；academic_work→学术记载 L4，D1 ref10063#0）。**五步顺序**：①验缺（区分检索未命中与原文无载，引 11.8.2 假缺环教训）"
    "②先库后网补原源 ③补不到作可复核负结果（2013 支出句 vs 2014 参与句并置，分界定在 2014）④原源不可得才降级替代、须标等级、冲突以一手为准 "
    "⑤最后落存疑（「未获确证」≠「不存在」；存疑须写缺口范围与已尽之力）。**留痕三件** exceptions／supplement／DOC_MINE 互校，台账齐备≠结论为真。"
    "顺序颠倒两例：先存疑后补源则旧标拖住正确结论；先替代后验缺则降级件固化假缺环。限度三：本序为本章实践归纳非全项目通则、处置常非线性、留痕只证流程。"
    "两 `>` 引文（2013 支出句、2014 参与句）均逐字。门禁：V68.11.8.4 零 FAIL、subsection-design PASS 3、md-bold 0、outline-dup 无本节点。"
    "V68 skeleton 359→358。"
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