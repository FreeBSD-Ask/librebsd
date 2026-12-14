# -*- coding: utf-8 -*-
"""008-6 g6-b059 · V36 14.7.1／14.7.2 T318 填充（14.0 注记 ref 11502 发行件与安装器段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b059"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b059-008-6"
now = "2026-12-10 01:10:00"
SRC = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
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
for i in range(4):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11502'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The portsnap(8) utility has been removed.",
         "Users are encouraged to fetch the ports tree by using pkg install git and then git clone https://git.FreeBSD.org/ports.git /usr/ports .")
q2 = cut("A new fwget(8) utility inspects the system for peripherals that need firmware, and installs the appropriate packages for them.",
         "For now, only the PCI subsystem is supported, and only video firmware for Intel and AMD GPUs is known.")
q3 = cut("The pw(8) and bsdinstall(8) programs now create home directories for users in /home by default rather than /usr/home .",
         "The default symbolic link for /home , referencing /usr/home , is no longer created.")
q4 = cut("The default search path for terminfo databases in ncurses(3X) now includes /usr/local/share/terminfo ,",
         "facilitating the use of a database from ports or packages.")

EVS = [
    (evs[0], "14.0 说明记：portsnap(8) 已移除，鼓励用 pkg install git 后以 git clone 获取 ports 树（https://git.FreeBSD.org/ports.git /usr/ports）。", 0.9),
    (evs[1], "14.0 说明记：新增 fwget(8) 工具，检查系统中需要固件的外设并安装相应包；目前仅支持 PCI 子系统，且仅已知 Intel 与 AMD GPU 的视频固件。", 0.9),
    (evs[2], "14.0 说明记：pw(8) 与 bsdinstall(8) 现默认在 /home 而非 /usr/home 下创建用户家目录；指向 /usr/home 的 /home 默认符号链接不再创建。", 0.9),
    (evs[3], "14.0 说明记：ncurses(3X) 的 terminfo 数据库默认搜索路径现包含 /usr/local/share/terminfo，便于使用来自 ports 或包的数据库。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 portsnap(8) 移除、改以 pkg＋git 获取 ports 树——发行件的获取路径从专用工具转向包管理与版本控制的标准工具链。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 说明记 fwget(8) 自动检查外设并安装固件包——固件获取从手册步骤变为发行件内建能力，覆盖面（仅 PCI、Intel／AMD GPU）同时写明。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记 pw／bsdinstall 默认家目录改为 /home，旧符号链接不再创建——安装器的默认行为即验收面的一项，默认值变化须在说明中留痕。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记 terminfo 搜索路径纳入 /usr/local/share/terminfo——基本系统与包仓库的协作面以路径兼容方式验收。", evs[3]),
]
for idx, (ev, fact, conf) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11502", "block:references_fulltext:%s" % bid,
               [q1, q2, q3, q4][idx], "en", fact, "quote", "2023-11-20", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1 = [
    "14.7 讲 14.x 是现代服务器 FreeBSD 的成熟形态；14.7.1 问“成熟”的能力基线由什么构成。14.0 说明给的两条都在工具链。",
    "引文 A：portsnap(8) 已移除，鼓励用 pkg install git 后以 git clone 获取 ports 树。",
    "A 段是获取路径的换代：专用工具（portsnap）退场，标准工具链（pkg＋git）接位；成熟形态的一个标志是“不再需要专用工具”。",
    "引文 B：新增 fwget(8)，检查系统中需要固件的外设并安装相应包；目前仅支持 PCI，且只认识 Intel 与 AMD GPU 的视频固件。",
    "B 段是另一方向的成熟：把“找固件”这件琐事内建化；同时把覆盖面写死（仅 PCI、仅两家 GPU），避免过度承诺。",
    "thesis 说“成熟形态以能力基线定义”——两段正好给出基线的两个维度：工具链标准化（A）与能力内建化（B）。",
    "但“成熟”在这里不是完成态：fwget 只覆盖 PCI 与两家 GPU，说明基线是“够用且可扩展”，不是“全知全能”。",
    "portsnap 退场还有一层含义：ports 树的获取方式与 pkg 生态统一，用户不必理解两套机制；工具减少，认知负担随之下降。",
    "对自动化部署，这两条都利好：pkg＋git 可用配置管理统一驱动，fwget 让固件安装不再依赖人工查表。",
    "对文档，工具退场意味着旧教程失效；14.x 的文档维护要同步清理 portsnap 的旧指引，这是基线变化的隐性成本。",
    "与 14.7.2 的分工：本节记基线的构成（工具与能力），14.7.2 记验收面（发行件、包仓库、平台档位）。",
    "与 15.x 的呼应：pkgbase 时代基本系统本身包化，14.x 的 pkg＋git 路径是这一转变的前奏。",
    "限度：两段都是单点工具条目，不能据以推断整个工具链的成熟度；基线是否达标，须以发布件实测。",
    "小结：成熟形态的能力基线＝工具链标准化（portsnap→pkg＋git）＋能力内建化（fwget）；覆盖面被明确写死，成熟是可扩展的够用，不是全能。",
]

P2 = [
    "14.7.2 问成熟形态的验收要件。14.0 说明的两条分别落在安装器与库的路径兼容上。",
    "引文 A：pw(8) 与 bsdinstall(8) 现默认在 /home 而非 /usr/home 下创建用户家目录；指向 /usr/home 的 /home 默认符号链接不再创建。",
    "A 段是安装器默认值的变化：家目录路径、符号链接去留，都是用户可见的行为；默认值即验收面的一项。",
    "引文 B：ncurses(3X) 的 terminfo 数据库默认搜索路径现包含 /usr/local/share/terminfo，便于使用来自 ports 或包的数据库。",
    "B 段是基本系统与包仓库的路径兼容：第三方数据库放在约定位置即可被系统库发现，协作无需额外配置。",
    "thesis 说“验收面覆盖发行件、包仓库与平台档位三项”——A 对应发行件（安装器默认），B 对应包仓库（terminfo 路径）；平台档位一项本节无直接引文。",
    "这一点须在辨析中写明：档位验收的证据在 14.1.2 与平台支持页面，本节只补前两项。",
    "家目录默认值的变化还带来迁移成本：旧系统升级后 /home 与 /usr/home 的关系变化，脚本与备份路径都可能受影响；说明把变化写出来，是验收透明的一部分。",
    "terminfo 路径的兼容则体现“约定优于配置”：库的搜索路径接受 ports 的位置，用户无需设环境变量；协作面以最小惊讶原则验收。",
    "两条合看，验收的逻辑是“默认行为可预期”：安装器给出一致的家目录，库给出统一的搜索路径；可预期性本身就是成熟度的度量。",
    "与 14.7.1 的分工：14.7.1 记基线内容（工具与能力），本节记验收方式（默认行为与路径兼容）。",
    "与 14.7.3 的关系：稳定刻度（半年节奏）是验收的时间维度，14.7.3 记之。",
    "限度：两段都是行为变更条目，不含验收测试的细节；实际是否“无感”，须以升级实测为准。",
    "小结：验收要件＝安装器默认行为（家目录）＋库路径兼容（terminfo）；发行件与包仓库两项有据，平台档位一项留待 14.1.2 与本卷平台章节。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b059）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.7-14.x：现代服务器 FreeBSD 的成熟形态"


def write(path, sub, title, thesis, note, paras, qa, qb, ba, bb, ca, cb):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.7\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ca, ba) + "\n" + block(cb, bb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


write(BASE + r"\14.7.1-成熟形态的能力基线.md", "14.7.1", "成熟形态的能力基线",
      "14.0 于 2023 年 11 月发行，成熟形态以能力基线定义。",
      "2026-12-10 g6-b059 以 14.0 注记（ref 11502，L3）填充；工具链标准化＋能力内建化",
      P1, q1, q2, "14.0 说明记：portsnap 移除，改以 pkg＋git 获取 ports 树。",
      "14.0 说明记：fwget(8) 自动安装固件包（仅 PCI、Intel／AMD GPU）。",
      "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1))
write(BASE + r"\14.7.2-形态成熟的验收要件.md", "14.7.2", "形态成熟的验收要件",
      "验收面覆盖发行件、包仓库与平台档位三项。",
      "2026-12-10 g6-b059 以 14.0 注记（ref 11502，L3）填充；发行件与包仓库两项有据，档位留待他节",
      P2, q3, q4, "14.0 说明记：pw／bsdinstall 默认家目录改 /home，旧链接不再创建。",
      "14.0 说明记：terminfo 搜索路径纳入 /usr/local/share/terminfo。",
      "CL-RM-%d" % (cmin + 2), "CL-RM-%d" % (cmin + 3))

c.close()
r.close()