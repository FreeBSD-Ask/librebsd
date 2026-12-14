# -*- coding: utf-8 -*-
"""008-6 g6-b040 · V36 11.1.2 T318 填充（FreeBSD 11.0-RELEASE 说明，ref 11498）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b040"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b040-008-6"
now = "2026-12-09 10:20:00"
SRC = "FreeBSD PROJECT. FreeBSD 11.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                    "--tag", TAG, "--session", SESSION, "--count", "2"])
info = json.loads(out[out.index("{"):])
assert info.get("ok") is True, ("acquire failed", info, err)
cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
assert cmax - cmin == 1, (cmin, cmax)
print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(2):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11498'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("Initial support for the ARM AArch64 architecture", "(Sponsored by The FreeBSD Foundation)")
q2 = cut("The Release Engineering build tools have been updated to include support for building FreeBSD/arm64", "(r281802)")

EVS = [
    (evs[0], q1, "11.0 说明记：ARM AArch64 架构的初步支持已加入（r280259，基金会赞助）。", 0.9),
    (evs[1], q2, "同说明记：release engineering 构建工具已支持构建 FreeBSD/arm64 虚拟机与存储棒安装镜像（r281802）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "FreeBSD 11.0 加入 ARM AArch64 初步支持——架构版图自 x86 主导向 ARM 扩张。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 release engineering 已能为 arm64 构建虚拟机与存储棒镜像——扩张已进入发行件生产环节，但限于部分镜像类型。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11498", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2016-10-10", "day", conf, now, now])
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
    "11.1 讲 AArch64 进入正式发行体系；11.1.2 问的是扩张的幅度——版图从 x86 主导扩到 ARM，发行件的默认组合是否随之改变。11.0 的注记给了两条可核的事实。",
    "引文 A：ARM AArch64 架构的初步支持已加入，附带提交号与基金会赞助。关键词是“初步”：支持进入了树，但还不是完整的一级平台承诺。",
    "这一步的意义在于方向：此前 FreeBSD 的发行体系以 x86（i386／amd64）为主，ARM 只是板级移植；AArch64 的加入把 64 位 ARM 放进主线。",
    "引文 B：release engineering 的构建工具已支持构建 FreeBSD/arm64 的虚拟机与存储棒安装镜像，同样附提交号。",
    "这条比 A 更进一步：支持不只在源码里，还进入了发行件生产。能出镜像，才算“发行体系”接纳了该架构。",
    "但范围要看清：公告只列虚拟机与存储棒两类镜像，不是完整安装介质集合。发行件组合的扩张是分类型的，不是一次性全量。",
    "thesis 说“扩张改变发行件的默认组合”——方向成立，幅度须限定：11.0 的默认组合仍以 amd64／i386 为主，arm64 先以特定镜像类型进入。",
    "辨析还有一层：“初步支持”与“一级平台”不是一回事。一级平台要制品、包、安全支持与向后兼容四项承诺；11.0 的 arm64 只走到“可构建、可出部分镜像”。",
    "所以本节应把“扩张”写成两级：架构进入主线（A）与发行件部分接纳（B）；完整承诺要等到后续版本，不能由 11.0 的注记推出。",
    "与 11.1.1 的分工：11.1.1 记 arm64 进入发行的时间与协作；本节记扩张的幅度与发行件组合的变化。时间与幅度，两节各写一面。",
    "与 11.1.3 的呼应：11.1.3 记 Tier-1 的门槛定义；本节的两条事实正好卡在门槛之下——有支持、有镜像，但未达四项承诺。",
    "与 11.2.x 的衔接：新架构进入后，启动、设备与用户空间连续性都要重做；11.1.2 只记“进来了多少”，11.2 记“进来后要补什么”。",
    "发行件组合为什么重要？因为它决定用户能装什么。源码支持对开发者有意义，镜像支持才对普通用户有意义；B 的门槛比 A 高。",
    "为什么先出虚拟机与存储棒镜像？因为 arm64 的早期用户多在虚拟化与开发板上，这两类介质覆盖主要场景；完整安装介质要等硬件与引导链更稳。",
    "对读者的提示：判断一个架构“进入发行体系”到什么程度，看三件事——源码支持、镜像类型、包集合；三件齐了才谈一级平台。",
    "限度：公告只列两项事实，不含 arm64 的用户规模、硬件名单与后续排期；本节不把“初步支持”读成“完成”。",
    "小结：11.0 的 arm64 扩张是“源码初步支持＋部分发行镜像”的两级进入；发行件组合改变方向明确、幅度有限，完整承诺尚未到位。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11498#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b040）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）\11.1-AArch64 进入正式发行体系与系统版图扩张"
p = BASE + r"\11.1.2-架构覆盖的扩张幅度.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 11\nsection: 11.1\nsubsection: 11.1.2\n"
      "thesis: 架构版图由 x86 主导扩至 ARM，扩张改变发行件的默认组合。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b040 以 11.0 注记（ref 11498，L3）两条事实填充；辨析“初步支持”与“一级平台”两级\n---\n")
s = (fm + "# 11.1.2 架构覆盖的扩张幅度\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：ARM AArch64 初步支持加入（r280259）。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：release engineering 支持构建 arm64 虚拟机与存储棒镜像（r281802）。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()