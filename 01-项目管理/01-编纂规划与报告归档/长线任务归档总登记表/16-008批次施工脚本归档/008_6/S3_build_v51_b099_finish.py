# -*- coding: utf-8 -*-
"""008-6 g6-b099 收尾：7.1.1／5.1.5 各立独立 claim（复用 EV-RM-094096），并完成 2.3.1／2.3.2／6.2.4。"""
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
BATCH = "supp-V51-b099-008-6"
FLBATCH = "008-6-g6-b099-v51fork-20261213"
STAMP = "2026-12-13T02:00:00"
now = "2026-12-13 02:00:00"
DISC = "引用时按 L4 纪律：以上为邮件列表当事人一手自述，属过程性证据，具体技术结论仍须以源码与提交记录复核为准，不得单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                    "--scope", "tag", "--tag", "008-6-g6-b099b",
                    "--session", "DESKTOP-M5P610N:main-b099b", "--count", "2"])
info = json.loads(out[out.index("{"):])
assert info.get("ok") is True, ("acquire failed", info, err)
nmin, nmax = int(info["min_claim_id"]), int(info["max_claim_id"])
assert nmax - nmin == 1
print("lock ok", nmin, nmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])

c = duckdb.connect(HC)
# 释放 094096 的 fill_link（由主会话操作审计库）
a = duckdb.connect(HA)
a.execute("delete from fill_link where claim_id='CL-RM-094096' and target_uid='SS-0011447'")
print("fill_link 094096 删除", a.fetchall() if False else "done")

# 立两条新 claim，复用既有证据 EV-RM-094096
cA = "CL-RM-%d" % nmin   # 5.1.5
cB = "CL-RM-%d" % (nmin + 1)  # 7.1.1
TEXTS = {
    cA: "2003 年公告只以技术语汇陈述动机、不评价原项目人事；后出手册才以“frustrated”叙述当时情绪。",
    cB: "公告以第一人称直陈（“近几个月我一直在研究……现在已准备好接受更广参与”），句中夹口语与时态失校，语气近乎当面交谈。",
}
for cid in (cA, cB):
    if c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0:
        c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
          status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
          values (?,?,?,?,?,?,?,?,?,?,?)""",
                  [cid, TEXTS[cid], "FACT", "L4", "引文逐字自邮件档；禁写必然注定", "supported",
                   "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
        nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
        c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
                  [nid, cid, "EV-RM-094096", "primary", now])
        print("claim 写入", cid)


def blk(cid, date_cn, summary):
    return ("<!-- ROW_MINE: freebsd-hackers.messages.1274472 -->\n"
            "**当事人自述**（证据等级：L4，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V51 分叉公告批 b099）\n\n"
            + date_cn + "，" + summary + DISC + "\n")


# 重写 5.1.5 与 7.1.1（换用独立 claim）
JOBS_RW = [
    (B + r"\第5章-争议、批评与自我反思：创新路线的长期影响\5.1-创建争议与技术路线选择\5.1.5-创建时刻的措辞分寸.md",
     "5.1.5", "5.1", "创建时刻的措辞分寸",
     "2003 年公告只以技术语汇陈述动机，不评价原项目人事；后出手册才以“frustrated”叙述当时情绪。",
     cA, "SS-0011447", "V51.5.1.5",
     "2003 年 7 月 16 日",
     "公告以第一人称陈述“近几个月我在研究并动手做 BSD 内核的新方法，已经雪球成远为宏大的项目，现欢迎更广参与”——只以技术语汇陈述动机，不评价原项目人事，分寸克制。"),
    (B + r"\第7章-美学：DragonFly BSD 的命名、符号与仪式\7.1-美学的证据与载体：邮件语体、代码注释、man 页与命名\7.1.1-公告首帖的第一人称直陈.md",
     "7.1.1", "7.1", "公告首帖的第一人称直陈",
     "公告以第一人称陈述取舍，句中夹口语与时态失校，语气近乎当面交谈。",
     cB, "SS-0011502", "V51.7.1.1",
     "2003 年 7 月 16 日",
     "公告首帖以第一人称直陈取舍与语气：“Hello everyone! 近几个月我一直在研究……现在已准备好接受更广参与”——夹口语与时态失校，语气近乎当面交谈。"),
]
for path, sub, sec, title, thesis, cid, uid, key, date_cn, summary in JOBS_RW:
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: " + sec.split(".")[0] + "\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  2026-12-13 g6-b099 以分叉公告（ref freebsd-hackers 1274472，L4）填充；公告只陈述技术动机、不涉人事\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + blk(cid, date_cn, summary) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""",
              [cid, uid, 1, True, "fill_link_v0_20261207", FLBATCH, STAMP])
    print("rewrote", os.path.basename(path))

# 2.3.1／2.3.2／6.2.4 完成
JOBS_FIN = [
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.3-技术分道的观念根源：SMP 路线之争中的两种可扩展性观\2.3.1-细粒度锁路线的前提假设.md",
     "2.3.1", "2.3", "细粒度锁路线的前提假设",
     "该路线假定锁粒度可无限细分，而维护成本随粒度上升。",
     "2026-12-13 g6-b099 以分叉公告（ref freebsd-hackers 1274472，L4）填充；Dillon 对 5.x 细粒度锁的判断有据",
     "CL-RM-500196", "SS-0011315", "V51.2.3.1",
     "2003 年 7 月 16 日",
     "Dillon 明言“考虑过以 5.x 为基座，但它实在太 mutex 了，从 4.x 起步向前更快，而不是从 5.x 起步向后”——对细粒度锁路线的直接判断：粒度越细越重。"),
    (B + r"\第2章-工程哲学的物质基础：内核重构与可扩展性实验\2.3-技术分道的观念根源：SMP 路线之争中的两种可扩展性观\2.3.2-无锁线程基础设施的替代路径.md",
     "2.3.2", "2.3", "无锁线程基础设施的替代路径",
     "公告把 UP->SMP 改造置于全新的无锁轻量线程基础设施之上，形成与细粒度锁不同的替代路径。",
     "2026-12-13 g6-b099 以分叉公告（ref freebsd-hackers 1274472，L4）填充；LWKT 无锁路径逐字有据",
     "CL-RM-500197", "SS-0011316", "V51.2.3.2",
     "2003 年 7 月 16 日",
     "公告称其证明性工作把 5.x 早期 UP→SMP 转换置于“全新的无锁轻量内核线程基础设施”之上——含 LWKT、中断线程与系统进程的纯线程，构成与细粒度锁不同的替代路径。"),
    (B + r"\第6章-DragonFly BSD 传言、都市传说、习俗与对象边界\6.2-DragonFly BSD 习俗考据\6.2.4-公告末段只留一句吉祥物.md",
     "6.2.4", "6.2", "公告末段只留一句吉祥物",
     "分叉公告在末段以一句自述提及吉祥物，未附图形与定名说明。",
     "2026-12-13 g6-b099 以分叉公告末段（ref freebsd-hackers 1274472，L4）填充；吉祥物一句自述有据",
     "CL-RM-500198", "SS-0011488", "V51.6.2.4",
     "2003 年 7 月 16 日",
     "公告末段一句“我又有了吉祥物！希望它也能在我 LAN 之外工作”自述提及吉祥物，未附图形与定名说明——公告里的吉祥物只此一句。"),
]
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
for path, sub, sec, title, thesis, note, cid, uid, key, date_cn, summary in JOBS_FIN:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: " + sec.split(".")[0] + "\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + blk(cid, date_cn, summary) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""",
              [cid, uid, 1, True, "fill_link_v0_20261207", FLBATCH, STAMP])
    print("wrote", os.path.basename(path))
    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "row_mine", "ROW_MINE:freebsd-hackers.messages.1274472", cid
            lines[i] = "\n".join(cols)
            done = True
            break
    assert done, key + " row missing"
# 7.1.1 的例外行更新
for i, ln in enumerate(lines):
    cols = ln.split("\t")
    if cols[0] == "V51.7.1.1":
        assert cols[4] == "open", (len(cols), cols[4])
        cols[4], cols[5], cols[6], cols[7] = "supplemented", "row_mine", "ROW_MINE:freebsd-hackers.messages.1274472", cB
        lines[i] = "\t".join(cols)

open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("b099 收尾完成")
a.close()
c.close()