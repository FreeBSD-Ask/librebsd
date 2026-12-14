"""写 changelog：008-5 T318 填充 b023 V68 11.5.3（声明点名的两名承办者）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b023：V68 11.5.3 skeleton→filled（两名承办者 Ken Westerback＋Bob Beck，点名句）"
CONTENT = (
    "008-5 第二十二例 T318。11.5.3「声明点名的两名承办者」：复用 ref 10126，新登记 claim CL-RM-499775＋EV-SUP-005722"
    "（academic_work→学术记载 D1 块 ref10126#0），钉点名句：Both Ken Westerback and I organized our end of it…Neither of us "
    "is willing to do it again（确指两人共同组织 OpenBSD 一端两年、处理 Google 文书、均不愿再做）。三条逐字引（全句＋Neither＋"
    "I would not support us spending effort）分层：确指／分工／意愿边界（两人都不愿再做＝事实陈述，Bob 我不支持再投入＝本人表态，"
    "while I won't directly speak for Ken 不代 Ken 立言）。辨承办者≠导师学生（办行政非做技术），论参与高度依赖小群承办者、机构无接续建制（承 11.5.4／11.7）。"
    "**坑**：① 多处中文引号在 Python 双引号串致 SyntaxError，改单引号包裹；② 补段两次方达 CJK≥1200；③ 锁被 142515 他会话持 not_owner 不 --force。"
    "**门禁**：V68.11.5.3 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 374→373。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-09"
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