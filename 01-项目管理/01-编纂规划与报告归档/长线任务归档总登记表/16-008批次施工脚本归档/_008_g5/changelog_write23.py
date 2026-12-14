"""写 changelog：008-5 T318 填充 b017 V68 11.4.3（单一人证的局限所在）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b017：V68 11.4.3 skeleton→filled（单一人证的局限所在，人证/项目页两端参看）"
CONTENT = (
    "008-5 第十七例 T318。11.4.3「单一人证的局限所在」：论证「仅有人证而无项目页时归属只能标存疑」。"
    "人证端＝新建 ref 11501（openbsd-tech 2014-03-13「GSoC proposal: Porting Capsicum to OpenBSD」串，"
    "Loganaden/Daniel/Jean-Philippe 多人自述拟做内核 Capsicum，claim CL-RM-499743 + EV-SUP-005701，"
    "marc m=139469899528847，逐字引句去折行保真）；官方端＝复用 ref 10063 activities 2014 段"
    "「participating organization in Google Summer of Code, 2014, with 5 participating students」只记人数不列项目"
    "（claim CL-RM-499693 + EV-SUP-005658，D1 块 ref10063#0 抬头学术记载 L4）。两端各缺一半→存疑，不作推定。"
    "**坑**：并发抢号——初用固定 id 11491/11500，他线已并发占用（Melange KMS／Flint 论文），致 claim 误挂错源；"
    "两次回滚后改「动态 max+1 + 事务 + 插入后断言 title==本批 TITLE」，落 ref 11501 方稳。ref.id 是 VARCHAR，"
    "max(id) 取字符串序（'999'>'11490'），须 max(CAST(id AS INT))。raw_headers 空，m= 从 raw mbox 文件名取（即 marc m）。"
    "**门禁**：11.4.3 相关零 FAIL；supplement-chain V68 仅余他线 V68.4.2.2 D6；outline-dup/md-bold/anchor-pair 清；"
    "subsection-design PASS 3（D2 mismatch=0）；sync-baseline 零漂移。V68 skeleton 379→378。"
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