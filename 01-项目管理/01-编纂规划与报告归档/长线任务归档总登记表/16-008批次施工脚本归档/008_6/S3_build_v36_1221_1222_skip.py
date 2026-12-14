# -*- coding: utf-8 -*-
"""008-6 g6-b060 · V36 12.2.1／12.2.2 T318 填充（12.0 注记 ref 11499 ARM 与赞助段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b060"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b060-008-6"
now = "2026-12-10 02:10:00"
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
if os.environ.get("SKIP_DB") != "1":
    for i in range(4):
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


q1 = cut("Support for the USB OTG serial terminal has been enabled on arm systems by default.",
         "[r337000]")
q2 = cut("Support for capsicum(4) has been enabled on armv6 and armv7 by default.",
         "[r338666] (Sponsored by The FreeBSD Foundation)")
q3 = cut("The bhyve(8) utility has been updated to allow controlling CPU topology from userland.",
         "[r335974] (Sponsored by iXsystems)")
q4 = cut("A new sysctl(8) , security.jail.vmm_allowed , has been added, which when set to 1 allows bhyve(8) use within a jail(8) .",
         "[r337023] (Sponsored by HardenedBSD, G2, Inc.)")

EVS = [
    (evs[0], "12.0 说明记（ARM 支持）：arm 系统默认启用 USB OTG 串口终端（r335004，基金会赞助）；armv6 与 armv7 镜像改为默认 EFI 启动（r336998）；新增为 PINE64-LTS 构建 aarch64 镜像的支持（r337000）。", 0.9),
    (evs[1], "12.0 说明记：armv6 与 armv7 默认启用 capsicum(4)（r338666，基金会赞助）。", 0.9),
    (evs[2], "12.0 说明记：bhyve(8) 可从用户态控制 CPU 拓扑（r332298），新增 virtio_scsi(4) 存储支持（r334940）与 NVMe 设备模拟（r335974），后两项由 iXsystems 赞助。", 0.9),
    (evs[3], "12.0 说明记：新增 sysctl security.jail.vmm_allowed，设为 1 时允许在 jail 内使用 bhyve(8)（r337023，由 HardenedBSD、G2, Inc. 赞助）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.0 说明记 ARM 三事（USB OTG 串口终端、armv6／armv7 默认 EFI、PINE64-LTS 镜像构建）——移植对象以“默认启用＋镜像可构建”转为维护对象，承诺落在默认配置上。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.0 说明记 armv6／armv7 默认启用 capsicum(4)——安全特性跟进到 32 位 ARM，说明该平台已进入与主平台同等的维护序列。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.0 说明记 bhyve 的 CPU 拓扑控制、virtio_scsi 与 NVMe 模拟，其中两项由 iXsystems 赞助——功能条目附赞助方，维护资源由厂商分担有据可查。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.0 说明记 jail 内 bhyve 的 sysctl 由 HardenedBSD 与 G2, Inc. 赞助——安全隔离特性由第三方组织投入，资源底账以赞助标注形式留存。", evs[3]),
]
SKIP_DB = os.environ.get("SKIP_DB") == "1"
for idx, (ev, fact, conf) in enumerate(EVS):
    if SKIP_DB:
        break
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11499", "block:references_fulltext:%s" % bid,
               [q1, q2, q3, q4][idx], "en", fact, "quote", "2018-10-11", "day", conf, now, now])
for cid, txt, ev in ([] if SKIP_DB else CLS):
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1 = [
    "12.2 讲平台角色在 12.x 期的转变；12.2.1 问“移植对象”如何变成“维护对象”。12.0 说明的 ARM 段给了判定标准。",
    "引文 A：arm 系统默认启用 USB OTG 串口终端；armv6 与 armv7 镜像改为默认 EFI 启动；新增为 PINE64-LTS 构建 aarch64 镜像的支持。",
    "三条都指向同一件事：ARM 不再是“能跑就行”的移植目标，而是有默认配置、有镜像产物的维护对象；默认值与构建产物是维护承诺的可见形式。",
    "引文 B：armv6 与 armv7 默认启用 capsicum(4)。",
    "B 段是更硬的指标：capsicum 是安全隔离框架，默认启用意味着该平台要接受与主平台相同的安全基线；跟上安全特性，才算进入维护序列。",
    "thesis 说“新平台由移植对象转为长期维护对象，维护承诺随之写入档位”——两段支持前半（默认启用、镜像构建），档位一词则须靠 12.0 之外的档位文档补证。",
    "这一点要辨析清楚：发行说明证明“维护动作在发生”，档位表才是“承诺的正式等级”；两者不可混同。",
    "从时序看，12.0 的这三条并非突然：armv6／armv7 在此前已进入 Tier-2，默认 EFI 与 capsicum 是维护深化的自然步骤。",
    "默认值的选择也有成本：启用 OTG 串口终端意味着更多驱动进入 GENERIC；镜像改 EFI 意味着安装介质结构变化；这些都不是零成本。",
    "对用户，默认启用的直接好处是“开箱可用”：不必再手工配置串口终端或 EFI 引导；维护承诺由此变成体验。",
    "对移植者，PINE64-LTS 镜像的加入意味着参考实现可复用；镜像构建脚本的维护成本由项目承担，而非每个用户各自摸索。",
    "与 12.2.2 的分工：本节记“角色转变的证据”，12.2.2 记“维护资源的来源”。",
    "与 12.1.x 的呼应：64 位成为主要环境的同一时期，32 位 ARM 也在获得默认启用的安全特性；平台格局的调整不是单向的。",
    "限度：三条都是 12.0 时点的快照，无法说明后续版本是否维持；维护承诺的持续性须逐版核对。",
    "小结：移植对象转维护对象的判据＝默认配置（OTG、EFI、capsicum）＋构建产物（PINE64-LTS 镜像）；档位等级另见档位文档，本节只证维护动作。",
]

P2 = [
    "12.2.2 问维护承诺的资源从哪来。12.0 说明的赞助标注提供了一份可数的底账。",
    "引文 A：bhyve(8) 可从用户态控制 CPU 拓扑；新增 virtio_scsi(4) 存储支持与 NVMe 设备模拟，后两项由 iXsystems 赞助。",
    "引文 B：新增 sysctl security.jail.vmm_allowed，设为 1 时允许在 jail 内使用 bhyve(8)，由 HardenedBSD、G2, Inc. 赞助。",
    "两段都是功能条目，但括号里的赞助方才是本节的重点：维护不是抽象承诺，而是具体组织投入的具体工作项。",
    "thesis 说“维护承诺要求持续测试资源，资源由基金会与厂商分担”——赞助标注直接支持“分担”这一半；测试资源的具体形态（CI、硬件）说明未给。",
    "这一辨析不可省：赞助标注证明“谁出钱出力”，不证明“测试覆盖到什么程度”；后者要靠项目文档与 CI 记录。",
    "从组织社会学看，赞助标注是一种公开记账：厂商获得署名，项目获得资源，读者获得可核的投入清单；三方各取所需。",
    "iXsystems 与 HardenedBSD 的出现也说明生态的层次：主机厂商（iXsystems）关心虚拟化与存储，安全项目（HardenedBSD）关心隔离机制；投入方向与自身利益一致。",
    "对史学读者，这类标注是研究“谁在维护 FreeBSD”的第一手材料：比访谈可靠，比新闻具体，且可逐年统计。",
    "但统计时要注意口径：赞助标注只覆盖“被标注的条目”，未标注的条目可能同样有投入；底账是下限，不是全貌。",
    "与 12.2.1 的分工：12.2.1 记平台角色转变，本节记资源来源；角色与资源互为条件——没有资源，角色转变无法维持。",
    "与 12.2.3 的呼应：资源不足时，技术债以驱动与固件的陈旧度显现；12.2.3 记债务，本节记投入。",
    "限度：四条引文都来自 12.0 一个版本，不能代表 12.x 全程；资源结构的变化须逐版比对。",
    "小结：维护资源以赞助标注留痕，基金会与厂商（iXsystems、HardenedBSD、G2）分担具体工作项；底账可数但只覆盖标注部分，测试资源形态另证。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11499#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b060）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.2-新平台从移植对象变成长期维护的平台"


def write(path, sub, title, thesis, note, paras, qa, qb, ba, bb, ca, cb):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.2\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ca, ba) + "\n" + block(cb, bb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


write(BASE + r"\12.2.1-移植对象转为维护对象.md", "12.2.1", "移植对象转为维护对象",
      "新平台由移植对象转为长期维护对象，维护承诺随之写入档位。",
      "2026-12-10 g6-b060 以 12.0 注记（ref 11499，L3）填充；默认配置＋构建产物为判据，档位另证",
      P1, q1, q2, "12.0 说明记（ARM）：OTG 串口终端默认启用、armv6／armv7 默认 EFI、PINE64-LTS 镜像。",
      "12.0 说明记：armv6／armv7 默认启用 capsicum(4)。",
      "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1))
write(BASE + r"\12.2.2-维护承诺的资源底账.md", "12.2.2", "维护承诺的资源底账",
      "维护承诺要求持续测试资源，资源由基金会与厂商分担。",
      "2026-12-10 g6-b060 以 12.0 注记（ref 11499，L3）填充；赞助标注＝可数底账（下限）",
      P2, q3, q4, "12.0 说明记：bhyve CPU 拓扑／virtio_scsi／NVMe，后两项由 iXsystems 赞助。",
      "12.0 说明记：jail 内 bhyve 的 sysctl 由 HardenedBSD、G2, Inc. 赞助。",
      "CL-RM-%d" % (cmin + 2), "CL-RM-%d" % (cmin + 3))

c.close()
r.close()