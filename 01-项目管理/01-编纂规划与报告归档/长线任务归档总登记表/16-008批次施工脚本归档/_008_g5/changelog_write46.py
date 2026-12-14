"""写 changelog：008-5 T318 填充 b041 V68 4.2.2（Gentoo 2016 翻盘先例）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b041：V68 4.2.2 skeleton→filled（Gentoo 2016 翻盘先例，新补一手源 ref11524）"
CONTENT = (
    "008-5 第四十例 T318。4.2.2「翻盘自有先例在案」：**新补一手源并写库**——ref 11524（Nicolas Sebrecht《Our GSoC 2016 with Gentoo》，"
    "2016-04-23，offlineimap.org；快照 07-网页参考/20261210_nicolas_gsoc2016_gentoo.html，sha256 28534a69…）＋fulltext FT-NULL-11524（9 848 字）＋"
    "raw_source SRC-ref:11524（academic_work／layer5／first_hand／reliability B）＋evidence EV-SUP-005788＋claim CL-RM-499854（L4）；"
    "写库走 guard PASS（524 566→498 748 行基数核对 rows==distinct==498 748）、lock acquire count1、rotate pre/post；release 报 not_owner 后 probe 确认 tag 已空，未 --force。"
    "**个案**：4/3 导师 1—5 分制评分（imapfw 居 1、3 位）；4/11 申请名额；4/13 得 5 席；4/20 管理员另请导师投票（各列 5 个偏好）并只采该投票定案，imapfw 全落选。"
    "**翻盘三要件**：先有技术评分排名、后有主观补投、定案只采后者；性质为规则内裁量（合规）而失制衡与可复核（投票细节不公开、理由仅邮件）。"
    "**先例之用**：把 4.2.3「技术评分约束不了终审」由推论坐实为实录；4.5 章再作个案剖析。限度：单一视角、管理员仅邮件转引、不推常态。"
    "两 `>` 引文逐字。坑：exceptions 原为 unresolvable（doubts:3068），改为 supplemented 并注『原判已解』；`#url` 非块索引；snapshot 落 07-网页参考（gitignore 不入库，全文以库为准）。"
    "门禁：V68.4.2.2 零 FAIL、subsection-design PASS 3、md-bold 0、outline-dup 无本节点。V68 skeleton 357→356。"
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