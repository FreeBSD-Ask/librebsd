"""写 changelog：008-5 T318 填充 b025 V68 11.5.5（退出声明的引用实例，负结果）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b025：V68 11.5.5 skeleton→filled（引用实例·负结果，复用 claim 避锁）"
CONTENT = (
    "008-5 第二十四例 T318。11.5.5「退出声明的引用实例」：负结果节，复用 claim CL-RM-499766＋EV-SUP-005716（不写库）。"
    "实测：全 openbsd 邮件库 0 命中该帖 Message-ID／in_reply_to／thread_refs（原帖未入本地库），特征词反查 2017-04 后命中皆无关技术贴；"
    "marc thread 无后续引用。结论：未见该声明被引作付费实习或项目自决讨论文本的实例（0 信任边界：未获转引≠绝无转引）。"
    "DOC_MINE 块复用 ref10126#0；正文 `>` 引尾句“It just doesn't have the benefit for/OpenBSD, especially/in light of the effort of the volunteers necessary to participate”（逐字，未另登记 evidence）。"
    "论勿把“声明存在”当“被广泛讨论”；“为何无人转引”（无人关心 vs 无人异议）留作悬置不遽断。直角引号 2 弯化。门禁：V68.11.5.5 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 372→371。"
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