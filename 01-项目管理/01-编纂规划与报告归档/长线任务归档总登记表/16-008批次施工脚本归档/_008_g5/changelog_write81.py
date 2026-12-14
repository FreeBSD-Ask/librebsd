"""写 changelog：008-5 T318 填充 b076 V68 4.10.1（未过者谁记没有制度明文）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b076：V68 4.10.1 skeleton→filled（聚合有失败数、个体无档、组织凭惯例）"
CONTENT = (
    "008-5 第七十五例 T318。4.10.1「未过者谁记没有制度明文」：复用 claim CL-RM-499187（ref 10029，官方文档 L3，D2）免写库；三 `>` 引文逐字"
    "（“410 students accepted”／“80% overall student success rate”／ref 10148“It’s also customary during this time for organizations to publish a post-GSoC wrap up report.”）。"
    "**三层记录**：聚合数 Google 记（成功率含失败数，410×80%⇒约 82 人可推）、个体档无人记、组织细节凭惯例（customary 非义务）。故设计「只取通过面」对个体成立、对聚合过强。"
    "**两向误用**：以成功率径直解释悬殊＝聚合当个体；因个体空白断言失败从未被记录＝个体当聚合。与 4.12.1 分工（落选者 vs 未完成者）。与 4.12.4 呼应（成功率无公式）。"
    "**坑**：无；CJK 1049→1211 三轮补段，每轮复验引文未动。门禁：V68.4.10.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 322→321。"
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
