# -*- coding: utf-8 -*-
"""008-6 g6-b042 · V36 12.5.1 T318 填充（FreeBSD 12.0-RELEASE 说明，ref 11499）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b042"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b042-008-6"
now = "2026-12-09 11:35:00"
SRC = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--tag", TAG, "--session", SESSION, "--count", "2"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
if not REUSE:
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

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The bsdinstall(8) installer and zfsboot(8) boot code", "(Sponsored by Klara Systems)")
q2 = cut("The loader(8) has been updated to support geli(8)", "[r336252]")

EVS = [
    (evs[0], q1, "12.0 说明记：bsdinstall(8) 与 zfsboot(8) 引导代码更新，允许 UEFI+GELI 安装选项（r338282，Klara 赞助）。", 0.9),
    (evs[1], q2, "同说明记：loader(8) 更新为支持 geli(8)，覆盖所有架构与所有类磁盘设备（r336252）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.0 说明记 bsdinstall／zfsboot 提供 UEFI+GELI 安装选项——固件、加密与安装流程在一个选项里接通。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 loader 支持 geli 且覆盖全架构与类磁盘设备——引导期解密成为链路前端。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11499", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2018-12-11", "day", conf, now, now])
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
    "12.5 讲 UEFI、磁盘加密与安装流程开始形成完整链路；12.5.1 要问的是：这条链路何时算完整。12.0 的注记给了两段可核的事实。",
    "引文 A：bsdinstall(8) 与 zfsboot(8) 的引导代码更新，允许 UEFI+GELI 安装选项，附提交号与赞助方。",
    "这句话把三件事绑在一个选项里：UEFI 是固件环境，GELI 是磁盘加密，安装器与 zfsboot 是流程。三者同现，才叫链路。",
    "引文 B：loader(8) 更新为支持 geli(8)，覆盖所有架构与所有类磁盘设备，同样附提交号。",
    "B 补的是引导期解密：加密根卷要能在 loader 阶段解锁，否则内核起不来。loader 的 geli 支持是链路的前端。",
    "两段合看，链路是“固件—loader—安装器”三段：UEFI 提供引导环境，loader 负责解密与加载，安装器把加密根卷装出来。",
    "thesis 说“形成完整链路”——成立，但有一个限定：公告写的是“安装选项”（option），不是默认。链路可用，不是默认开启。",
    "为什么强调这差别？“完整”可以是能力完整，也可以是默认完整；12.0 给的是前者。默认仍是不加密安装，加密是可选路径。",
    "与 12.5.2、12.5.3 的分工：12.5.2 记加密与启动的耦合点（恢复方案），12.5.3 记验收（一次安装即可引导加密根卷）；本节记链路的组成。",
    "与 12.4.x 的呼应：loader 在 12.x 同时经历 Lua 化（可编程）与 geli 支持（功能）；可编程与可解密是两条并行的增强。",
    "与 11.3.x 的衔接：11.x 的 UEFI 支持是引入与成熟；12.x 把它与加密、安装器拼成链路。两章合看，UEFI 从能引导走到能装加密系统。",
    "工程含义也值得说：UEFI+GELI 选项意味着安装器要处理 EFI 分区、密钥输入与 zfsboot 的配合；任一处缺失，链路就断。",
    "对用户的影响：加密安装从手工步骤变成安装器选项，门槛下降；但密钥管理与恢复仍是用户责任，链路完整不等于运维简单。",
    "对项目的影响：链路一旦成为选项，就要进入测试矩阵；UEFI+GELI 的组合测试比单一 UEFI 或单一 GELI 更贵。",
    "历史位置：12.0 是这条链路的成形点；后续版本把选项打磨成更顺的流程，但组成不变——固件、解密、安装。",
    "限度：公告只给两段，不含密钥管理、恢复介质与失败率；本节只按文本记链路的三个组成与“可选”限定。",
    "小结：12.0 把 UEFI、GELI 与安装器拼成一条可选链路：loader 全架构支持 geli，bsdinstall／zfsboot 提供 UEFI+GELI 选项；完整指能力，不是默认。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11499#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b042）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.5-UEFI、磁盘加密与安装流程开始形成完整链路"
p = BASE + r"\12.5.1-安装链路的完整化.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.5\nsubsection: 12.5.1\n"
      "thesis: UEFI、磁盘加密与安装流程在 12.x 形成完整链路。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b042 以 12.0 注记（ref 11499，L3）两段填充；辨析“完整”指能力、非默认\n---\n")
s = (fm + "# 12.5.1 安装链路的完整化\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：bsdinstall／zfsboot 提供 UEFI+GELI 安装选项（r338282）。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：loader 支持 geli，覆盖全架构与类磁盘设备（r336252）。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()