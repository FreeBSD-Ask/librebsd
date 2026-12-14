"""写 changelog：008-5 T318 填充 b054 V68 4.6.4（免责改不了参与者的协议）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b054：V68 4.6.4 skeleton→filled（四层关系与协议体裁差异）"
CONTENT = (
    "008-5 第五十三例 T318。4.6.4「免责改不了参与者的协议」：复用 claim CL-RM-499878＋ref 10147 定义句，不写库。"
    "**四层关系**：学生—Google（Contributor Agreement，须 accept）／组织—Google（Organization Agreement，须 accept）／项目—Google（无协议，仅公告声明）／**学生—项目（无协议，本节补出）**。"
    "声明替“无协议之层”划底线；对前两层一字不改，因它不在协议内。**星形协议结构**（Google 居中，组织与参与者各自立约）。**体裁差异**：accept terms（点击同意，可约束）vs usual disclaimer（单向告知，只提醒）。"
    "**坑**：规则定义句在提取文本中于“a GSoC”处断行且换行前带空格，无法作跨行逐字引文；改单行截取并在文中注明“原文在此断行”，保持逐字。CJK 1042 补“学生—项目无协议”一段达 1256。"
    "限度：协议全文未取、结构性推断、限 2026 版。门禁：V68.4.6.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 344→343。"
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
