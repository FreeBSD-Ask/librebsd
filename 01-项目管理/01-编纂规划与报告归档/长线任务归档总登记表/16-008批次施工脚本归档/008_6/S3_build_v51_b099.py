# -*- coding: utf-8 -*-
"""008-6 g6-b099 · V51 6 节以分叉公告（freebsd-hackers 1274472，2003-07-16）T306 填充。

复用既有 claim CL-RM-094096（公告首段）填 7.1.1 与 5.1.5；
新建 4 claim（A：三件并列目标；B：5.x 太 mutexed 的判断；C：无锁 LWKT 证明；D：吉祥物一句）填 5.1.1／2.3.1／2.3.2／6.2.4。
"""
import json
import os
import re
import subprocess

import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V51.tsv"
B = ROOT + r"\05-卷册大纲\第51卷-DragonFly BSD 文化、社会与哲学（2003–2026）"
TAG = "008-6-g6-b099"
SESSION = "DESKTOP-M5P610N:main-b099"
BATCH = "supp-V51-b099-008-6"
FLBATCH = "008-6-g6-b099-v51fork-20261213"
STAMP = "2026-12-13T01:00:00"
now = "2026-12-13 01:00:00"
DISC = "引用时按 L4 纪律：以上为邮件列表当事人一手自述，属过程性证据，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--scope", "tag", "--tag", TAG, "--session", SESSION, "--count", "4"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 3, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
assert c.execute("select count(*) from claim where claim_id='CL-RM-094096'").fetchone()[0] == 1
assert c.execute("select count(*) from raw_source where source_id='SRC-rowmine:freebsd-hackers.messages.1274472'").fetchone()[0] == 1

fb = duckdb.connect(r'03-原始史料库/11-邮件列表史料/01-freebsd/db/freebsd-hackers.duckdb', read_only=True)
body = fb.execute("select body from messages where id=?", ['1274472']).fetchone()[0]
for i in range(4):
    cid = "CL-RM-%d" % (cmin + i)
    n = c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0]
    assert n <= 1, (cid, n)


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return q


q1 = cut(body, "It is the intent of this project to take over development of the 4.x tree,",
         "to completely rewrite the packaging and distribution system.")
q2 = cut(body, "I considered starting with a 5.x base but it is simply",
         "rather then to start with 5.x and move backwards.")
q3 = cut(body, "This proving work involved implementing much of the earlier UP->SMP",
         "system processes amoung other things.")
q4 = cut(body, "Again, the site is below.", "all work from outside my LAN :-)")

EVS = [
    ("EV-SUP-099001", "CL-RM-%d" % cmin, "公告把项目意图写成三件并列的事：接管 4.x 树、把内核开发转向新 SMP 路径、完全重写打包与分发系统。", q1),
    ("EV-SUP-099002", "CL-RM-%d" % (cmin + 1), "公告称 5.x 基座“simply too heavily mutexed”，从 4.x 起步反而更快。", q2),
    ("EV-SUP-099003", "CL-RM-%d" % (cmin + 2), "公告称证明性工作把 5.x 早期 UP→SMP 改造置于全新无锁轻量内核线程基础设施之上（LWKT、中断线程、系统进程纯线程）。", q3),
    ("EV-SUP-099004", "CL-RM-%d" % (cmin + 3), "公告末段以一句自述提及吉祥物（I even have a mascot!），未附图形与定名说明。", q4),
]
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for idx, (ev, cid, fact, q) in enumerate(EVS):
    if c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0]:
        print("evidence 已存在", ev); continue
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-rowmine:freebsd-hackers.messages.1274472",
               "row_mine:freebsd-hackers.messages.1274472", q, "en", fact, "quote",
               "2003-07-16", "day", 0.9, now, now])
    if c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0]:
        print("claim 已存在", cid)
    else:
        c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
          status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
          values (?,?,?,?,?,?,?,?,?,?,?)""",
                  [cid, fact, "FACT", "L4", "引文逐字自邮件档；禁写必然注定", "supported",
                   "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
        nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
        c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
                  [nid, cid, ev, "primary", now])


def blk(cid, date_cn, summary):
    return ("<!-- ROW_MINE: freebsd-hackers.messages.1274472 -->\n"
            "**当事人自述**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V51 分叉公告批 b099）\n\n"
            + date_cn + "，" + summary + DISC + "\n")


JOBS = [
    (B + r"\第5章-争议、批评与自我反思：创新路线的长期影响\5.1-创建争议与技术路线选择\5.1.1-公告所列的三项工程目标.md",
     "5.1.1", "5.1", "公告所列的三项工程目标",
     "分叉公告把意图写成三件并列的事：接管 4.x 树、把内核开发转向新的 SMP 路径、完全重写打包与分发系统。",
     "2026-12-13 g6-b099 以分叉公告（ref freebsd-hackers 1274472，L4）填充；三件并列目标逐字有据",
     [blk("CL-RM-%d" % cmin, "2003 年 7 月 16 日",
          "Dillon 的公告把项目意图写成三件并列：接管 4.x 树的开发、把内核开发推向全新的 SMP 路径、并完全重写打包与分发系统——三件目标以技术语汇并列陈述。")],
     "SS-0011443", "V51.5.1.1"),
    (B + r"\第5章-争议、批评与自我反思：创新路线的长期影响\5.1-创建争议与技术路线选择\5.1.5-创建时刻的措辞分寸.md",
     "5.1.5", "5.1", "创建时刻的措辞分寸",
     "2003 年公告只以技术语汇陈述动机，不评价原项目人事；后出手册才以“frustrated”叙述当时情绪。",
     "2026-12-13 g6-b099 以分叉公告（复用 CL-RM-094096，L4）填充；公告只陈述技术动机、不涉人事",
     [blk("CL-RM-094096", "2003 年 7 月 16 日",
          "公告以第一人称陈述“近几个月我在研究并动手做 BSD 内核的新方法，已经雪球成远为宏大的项目，现欢迎更广参与”——只以技术语汇陈述动机，不评价原项目人事，分寸克制。")],
     "SS-0011447", "V51.5.1.5"),
    (B + r"\第7章-美学：DragonFly BSD 的命名、符号与仪式\7.1-美学的证据与载体：邮件语体、代码注释、man 页与命名\7.1.1-公告首帖的第一人称直陈.md",
     "7.1.1", "7.1", "公告首帖的第一人称直陈",
     "公告以第一人称陈述取舍，句中夹口语与时态失校，语气近乎当面交谈。",
     "2026-12-13 g6-b099 以分叉公告首段（复用 CL-RM-094096，L4）填充；第一人称与口语语气有据",
     [blk("CL-RM-094096", "2003 年 7 月 16 日",
          "公告首帖以第一人称直陈取舍与语气：“Hello everyone! 近几个月我一直在研究……现在已准备好接受更广参与”——夹口语与时态失校，语气近乎当面交谈。")],
     "SS-0011502", "V51.7.1.1"),
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.3-技术分道的观念根源：SMP 路线之争中的两种可扩展性观\2.3.1-细粒度锁路线的前提假设.md",
     "2.3.1", "2.3", "细粒度锁路线的前提假设",
     "该路线假定锁粒度可无限细分，而维护成本随粒度上升。",
     "2026-12-13 g6-b099 以分叉公告（ref freebsd-hackers 1274472，L4）填充；Dillon 对 5.x 细粒度锁的判断有据",
     [blk("CL-RM-%d" % (cmin + 1), "2003 年 7 月 16 日",
          "Dillon 明言“考虑过以 5.x 为基座，但它实在太 mutex 了，从 4.x 起步向前更快，而不是从 5.x 起步向后”——对细粒度锁路线的直接判断：粒度越细越重。")],
     "SS-0011315", "V51.2.3.1"),
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.3-技术分道的观念根源：SMP 路线之争中的两种可扩展性观\2.3.2-无锁线程基础设施的替代路径.md",
     "2.3.2", "2.3", "无锁线程基础设施的替代路径",
     "公告把 UP->SMP 改造置于全新的无锁轻量线程基础设施之上，形成与细粒度锁不同的替代路径。",
     "2026-12-13 g6-b099 以分叉公告（ref freebsd-hackers 1274472，L4）填充；LWKT 无锁路径逐字有据",
     [blk("CL-RM-%d" % (cmin + 2), "2003 年 7 月 16 日",
          "公告称其证明性工作把 5.x 早期 UP→SMP 转换置于“全新的无锁轻量内核线程基础设施”之上——含 LWKT、中断线程与系统进程的纯线程，构成与细粒度锁不同的替代路径。")],
     "SS-0011316", "V51.2.3.2"),
    (B + r"\第6章-传闻、传说与史实：对 DragonFly 的早期叙述\6.2-分叉事实与早期叙述\6.2.4-公告末段只留一句吉祥物.md",
     "6.2.4", "6.2", "公告末段只留一句吉祥物",
     "分叉公告在末段以一句自述提及吉祥物，未附图形与定名说明。",
     "2026-12-13 g6-b099 以分叉公告末段（ref freebsd-hackers 1274472，L4）填充；吉祥物一句自述有据",
     [blk("CL-RM-%d" % (cmin + 3), "2003 年 7 月 16 日",
          "公告末段一句“我又有了吉祥物！希望它也能在我 LAN 之外工作”自述提及吉祥物，未附图形与定名说明——公告里的吉祥物只此一句。")],
     "SS-0011488", "V51.6.2.4"),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")

made = 0
for path, sub, sec, title, thesis, note, blocks, uid, key in JOBS:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: " + sec.split(".")[0] + "\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + "\n".join(blocks) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", s)
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", FLBATCH, STAMP])
    made += len(cids)

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "row_mine", "ROW_MINE:freebsd-hackers.messages.1274472", cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("b099 完成：6 节 filled、6 ROW_MINE 块、claim 4（2 复用）、fill_link 6、exceptions 6")
c.close()
fb.close()