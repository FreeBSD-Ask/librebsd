"""写 changelog：008-5 T318 填充 b027 V68 11.6.2（项目自决的传统根基）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b027：V68 11.6.2 skeleton→filled（项目自决的传统根基，复用 claim 免写库）"
CONTENT = (
    "008-5 第二十六例 T318。11.6.2「项目自决的传统根基」：**复用 claim CL-RM-499717 免写库**（acquire 后确认无需写即 abort 清锁）。"
    "素材 ref 11487（Bob Beck 2014-02-25 公告 usual disclaimer）：「doing anything with GSOC does *not* guarantee the result will end up "
    "in OpenBSD or any related project」——基金会把「参与 GSoC」与「项目采纳成果」切成两层，采纳权归项目自身。"
    "DOC_MINE ref11487#0 抬头官方文档 L4，正文 `>` 引该 disclaimer 句（逐字 True）。论自决在组织形态（项目自持代码与评审权）非合同条款"
    "（无合同可依、靠惯例）；「办归办、收归收」；钱与名额在哪≠话语权在哪；承 11.6.1 语境（谁在说 vs 什么算数）与 11.5 退出伏笔（退出是收回「办」不触「收」）。"
    "**坑**：md-bold FAIL 1（的**组织形态** 左缺空格）→改 的 **…**；CJK 941 补段达 1295；锁 acquire 后 release 报 not_owner（锁文件仍本 tag 但进程退出判无主）→abort --tag 清掉（ok:true）。"
    "门禁：V68.11.6.2 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 370→369。"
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