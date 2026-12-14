"""写 changelog：008-5 T318 填充 b043 V68 4.3.4（冲突处置无成文规程）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b043：V68 4.3.4 skeleton→filled（冲突处置无规程；规则负结果四词零命中）"
CONTENT = (
    "008-5 第四十二例 T318。4.3.4「处置冲突没有成文规程」：复用 ref 11524／claim CL-RM-499854 免写库，另引 ref 10147「Google may accept or reject "
    "any Organization at its sole discretion.」逐字。**规则面负结果**（编程核 2026 版全文）：appeal／grievance／complaint／review process 均零；"
    "dispute 仅 1 处指 Google 自行裁决资格；arbitration 仅 1 处涉津贴支付——遴选争议无处置条款。**组织面**：Gentoo 案处置为三步临时动作"
    "（另发投票／以投票定案／邮件回复），无预设程序；引「No constructive exchanges…Only a late opaque poll」「We both would certainly not have make "
    "this GSoC with Gentoo…」逐字。**后果三**：处置因人而异、无留痕义务、无救济渠道，最后手段为退出。**结构性**：轻制度治理把内部争议留在制度外；"
    "与 4.1.4 同构（大体系对小的只裁量不申诉，小体系对更小的亦然）。限度三：其他组织或另有内部规程未见、结论限 2026 版、管理员一方内部约定存而不论。"
    "门禁：V68.4.3.4 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 355→354。"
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
