# -*- coding: utf-8 -*-
"""008-6 g6-b035 · V36 15.3.2 T318 填充（FreeBSD 15.0-RELEASE 说明，ref 3917）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b035"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b035-008-6"
now = "2026-12-09 07:40:00"
SRC = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                    "--tag", TAG, "--session", SESSION, "--count", "4"])
info = json.loads(out[out.index("{"):])
assert info.get("ok") is True, ("acquire failed", info, err)
cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
assert cmax - cmin == 3, (cmin, cmax)
print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
# 双检：锁分配号必须仍在库中空缺
for i in range(4):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='3917' and block_index=0").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q
    return q


q1 = cut("Upgrading FreeBSD should only be attempted", "Internet connectivity.")
q2 = cut("The FreeBSD-base package repository will need to be enabled", "FreeBSD-pkg-bootstrap-15.0.pkg")
q3 = cut("For users of PRERELEASE, ALPHA, and BETA builds", "pkg(8) utility.")
q4 = cut("Source-based upgrades from previous versions", "releng/15.0 branch.")

EVS = [
    (evs[0], q1, "15.0 说明记：升级前应先备份全部数据与配置；发行件路径仍由 freebsd-update(8) 支持（快照与 RELEASE 间二进制升级），只更新未修改的用户态与 GENERIC 内核，须联网。", 0.9),
    (evs[1], q2, "同说明记：包化升级前须启用 FreeBSD-base 仓库，并先以 pkg add 装入 bootstrap 包（按 uname -p 取架构）。", 0.9),
    (evs[2], q3, "同说明记：15.0 的 PRERELEASE／ALPHA／BETA 用户因基础设施临门变动，不能直接用 pkg(8) 升级，须从源码树手工拷贝。", 0.9),
    (evs[3], q4, "同说明记：从源码升级仍支持，编译 releng/15.0 分支即可。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "FreeBSD 15.0 说明仍以备份为升级前提，并保留 freebsd-update(8) 发行件升级路径——包化不是唯一通道。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "同说明记包化升级须先启用 FreeBSD-base 仓库并装入 bootstrap 包——包路径依赖一个包外前置步骤。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "同说明记 15.0 预发布用户不能直接用 pkg(8) 升级，须从源码树手工拷贝——“路径缩短”有例外。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "同说明记从源码升级仍支持（编译 releng/15.0）——发行件、包、源码三条路径在 15.0 并存。", evs[3]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:3917", "block:references_fulltext:485864", q, "en", fact, "quote",
               "2025-11-27", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P = [
    "15.0 的升级说明把路径分三段写：发行件、包、源码。三节并列本身就是信号——包化升级是新增的一条路，不是唯一的路。",
    "引文 A 先把旧路写清楚：发行件升级仍由 freebsd-update(8) 支持，快照与 RELEASE 之间可作二进制升级；它只更新未修改的用户态工具与 GENERIC 内核，且要求主机联网。",
    "A 的开头还有一句前提：升级前应先备份全部数据与配置文件。这句放在最前，说明官方对升级的第一保证是备份，而不是回退。",
    "引文 B 是包化路径：升级前要先启用 FreeBSD-base 仓库，还要先以 pkg add 装入一个 bootstrap 包，架构按 uname -p 取。",
    "这一步值得注意：包化升级仍依赖一个“包外”的引导动作——先装一个包，才能用包升级基本系统。路径缩短了一半，门槛前移了一步。",
    "引文 C 是反例：15.0 的 PRERELEASE／ALPHA／BETA 用户因基础设施临门变动，不能直接用 pkg(8) 升级，须从源码树手工拷贝所需文件，或走校验和验证的另一法。",
    "这条说明“路径缩短”有例外：预发布用户反而回到手工。包化不是普适解，它依赖仓库、签名与引导包全部就位。",
    "引文 D：从源码升级仍支持，编译 releng/15.0 分支即可。三条路并存——freebsd-update、pkg、源码。",
    "thesis 说“升级由包替换而非发行件重装，路径缩短且可回退”，须逐条对：包替换成立（对 pkgbase 安装）；“而非发行件重装”不成立（freebsd-update 仍是首条官方路径）；“路径缩短”有条件（预发布例外）；“可回退”无据（公告只要求备份，未承诺回退）。",
    "为什么“可回退”难承诺？因为 base 包与内核、引导块、仓库签名联动，回退不是反向 pkg upgrade 一条命令。公告不给承诺，是诚实的边界，不是遗漏。",
    "备份与回退的区别要讲清：备份是事前留底，回退是事后恢复系统状态；前者是用户责任，后者是机制能力。15.0 的说明只给了前者。",
    "与 15.3.1 的分工：15.3.1 记三段统一（安装、升级、维护共用一套元数据）；本节记升级路径如何被包化，以及新旧路径的并存与例外。",
    "与 15.1.x 的呼应：pkgbase 把 base 拆成包，升级才可能用包工具；但 FreeBSD-base 仓库默认禁用，所以升级第一步是显式启用，而不是直接 pkg upgrade。",
    "三条路径的差异可以一句话概括：freebsd-update 面向未修改系统，pkg 面向包化安装，源码面向自建。选择取决于安装形态，不取决于偏好。",
    "历史位置也要说：15.0 是过渡版本，三条路并存是过渡期的常态；若后续版本收敛到包路径，freebsd-update 才会退场。thesis 写的是终态，公告给的是过渡态。",
    "对读者的提示：读升级说明先看“哪类安装用哪条路”，再看例外；把并存读成替代，会误判迁移进度。",
    "限度：公告是操作文档，不给成功率、回退窗口与已知失败案例；本节只按公告记四条路径事实与一句备份前提。",
    "小结：15.0 的升级是“包路径新增、旧路径保留、预发布例外、备份先行”；thesis 宜改述为“升级以包替换为新增路径，旧发行件通道并存，回退未承诺”。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref3917#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b035）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）\15.3-安装、升级与基本系统维护由新的模型重新统一"
p = BASE + r"\15.3.2-升级路径的包化改造.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 15\nsection: 15.3\nsubsection: 15.3.2\n"
      "thesis: 升级由包替换而非发行件重装，路径缩短且可回退。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b035 以 FreeBSD 15.0-RELEASE 说明（ref 3917，L3）填充；辨析“替代／缩短／可回退”三断言\n---\n")
s = (fm + "# 15.3.2 升级路径的包化改造\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：升级先备份；freebsd-update 路径仍在，只更新未修改系统。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 1), "说明记：包化升级须先启用 FreeBSD-base 仓库并装 bootstrap 包。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 2), "说明记：15.0 预发布用户不能直接用 pkg(8) 升级，须手工拷贝。") + "\n"
     + block(bid, "CL-RM-%d" % (cmin + 3), "说明记：从源码升级仍支持，编译 releng/15.0。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()