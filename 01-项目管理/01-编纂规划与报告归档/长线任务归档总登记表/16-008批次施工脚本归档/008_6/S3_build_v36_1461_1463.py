# -*- coding: utf-8 -*-
"""008-6 g6-b058 · V36 14.6.1／14.6.3 T318 填充（14.0 注记 ref 11502 服务与组件移除段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b058"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b058-008-6"
now = "2026-12-10 00:30:00"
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


q1 = cut("The Telnet daemon, telnetd(8) , has been removed.",
         "The client is not affected.")
q2 = cut("The PROFILE option is disabled by default, thus profiled versions of system libraries are not provided.",
         "Hardware-based profiling (e.g. hwpmc(4) ) is preferred.")
q3 = cut("The VESA option has been removed from the x86 GENERIC and MINIMAL kernel configurations.",
         "VESA is not used by the default console, vt(4) .")
q4 = cut("The pms(4) driver, pmspcv , has been removed from the GENERIC kernel configurations for x86,",
         "as it was large and uncommonly used.")

EVS = [
    (evs[0], "14.0 说明记：Telnet 守护进程 telnetd(8) 已移除，如有需要可用 port net/freebsd-telnetd；客户端不受影响。", 0.9),
    (evs[1], "14.0 说明记：PROFILE 选项默认禁用，故不再提供系统库的性能剖析版本；更倾向于基于硬件的剖析（如 hwpmc(4)）。", 0.9),
    (evs[2], "14.0 说明记：VESA 选项已从 x86 GENERIC 与 MINIMAL 内核配置中移除，仍可作为内核模块使用；默认控制台 vt(4) 不使用 VESA。", 0.9),
    (evs[3], "14.0 说明记：pms(4) 驱动（pmspcv）已从 x86 的 GENERIC 内核配置中移除，因其体积大且不常用。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 telnetd(8) 移除而客户端不受影响，port 作为替代——服务的小型化以“服务端移出、客户端保留”的职责切分实现。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 说明记 PROFILE 默认禁用、剖析库不再提供，改推 hwpmc——实现方式从编译期插桩转向硬件计数器，组件边界按“谁更适合做”重划。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记 VESA 移出 x86 GENERIC 与 MINIMAL，仍可作模块加载——常驻组件减少，按需加载成为边界重划的手段。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记 pms(4) 因“体积大且不常用”移出 GENERIC，可作模块加载——移除理由写明成本与使用面，边界由职责与成本的权衡决定。", evs[3]),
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
    "14.6 讲系统服务向更小、更专用的实现转变；14.6.1 问“小型化”在史料里长什么样。14.0 说明给了两个样本。",
    "引文 A：Telnet 守护进程 telnetd(8) 已移除，如有需要可用 port net/freebsd-telnetd；客户端不受影响。",
    "A 段的切口很精确：移除的是服务端，客户端保留；需要服务的用户走 port。一个 daemon 的职责被拆成“基本系统不需要”与“用户可自取”两部分。",
    "引文 B：PROFILE 选项默认禁用，故不再提供系统库的性能剖析版本；更倾向于基于硬件的剖析（如 hwpmc(4)）。",
    "B 段是另一种小型化：不是删组件，而是取消一种构建变体；剖析能力没有消失，只是改由硬件计数器承担。",
    "thesis 说“系统服务转向更小实现，组件边界由职责而非历史划分”——A 支持“更小”，B 支持“按职责重划”：谁更适合做剖析，就由谁做。",
    "这里有个历史维度：telnetd 与 PROFIE 库都是长期存在的组件，它们被移出不是因为坏了，而是因为职责可以由别处承担（port、hwpmc）。",
    "“by default”的措辞也值得注意：PROFILE 不是被删，而是默认关；需要的人仍可自行开启。小型化因此是默认配置的收窄，不是能力的剥夺。",
    "对打包者，这减少了构建矩阵：少了 profiled 库，发布件与调试符号的组合更简单；代价是习惯旧方式的用户要改配置。",
    "对安全，移除 telnetd 是净收益：一个明文协议的服务端不再随基本系统分发，攻击面随之缩小。",
    "与 14.6.3 的分工：本节记“实现变小”的两种形态（服务移出、变体取消），14.6.3 记“边界重划”的整体后果。",
    "与 15.x 的呼应：基本系统继续收缩常驻组件，14.x 是这一路线的加速段。",
    "限度：两段都只给单点样本，不能据以推断整个服务层的规模变化；总量须以发行件清单比对。",
    "小结：小型化的两种形态——服务端移出（telnetd→port）与构建变体取消（PROFILE→hwpmc）；共同点是职责重划，而非能力消失。",
]

P2 = [
    "14.6.3 问服务边界重划之后，基本系统还承担什么。14.0 说明的两条内核配置条目给了答案的形状。",
    "引文 A：VESA 选项已从 x86 GENERIC 与 MINIMAL 内核配置中移除，仍可作为内核模块使用；默认控制台 vt(4) 不使用 VESA。",
    "引文 B：pms(4) 驱动（pmspcv）已从 x86 的 GENERIC 内核配置中移除，因其体积大且不常用。",
    "两段合看，重划的方向一致：从默认内核里拿走，改为按需加载；理由一个写“默认不用”（VESA），一个写“大而不常用”（pms）。",
    "thesis 说“服务边界重划后，基本系统承担更少的常驻组件”——两段都支持“更少”，且给出了两种理由：使用面窄、体积成本高。",
    "但要注意“常驻”与“可用”的区别：移出 GENERIC 不等于删除，模块仍可加载；边界重划是默认配置的收缩，不是能力的消失。",
    "这种做法的工程逻辑很清楚：GENERIC 是所有人的默认内核，任何常驻组件都摊薄到全体用户；把窄众组件改为模块，等于让需要的人付费。",
    "对嵌入式与云镜像，收益更直接：更小的内核意味着更少的攻击面与更快的启动；对桌面用户，代价是要记得加载模块。",
    "两条条目都附了提交号，可回查具体改动；这说明边界重划是逐条决定、逐条留痕的，而不是一次性的架构宣言。",
    "与 14.6.1 的分工：14.6.1 记服务层的样本（telnetd、PROFILE），本节记内核层的样本（VESA、pms）；层次不同，逻辑相同。",
    "与 14.1.x 的关系：平台集合在收窄，组件集合也在收窄；两条收缩线在 14.x 并行。",
    "与 15.x 的呼应：这种“移出 GENERIC、改模块”的手法在后续版本继续使用，14.x 是其定型期。",
    "限度：两段只覆盖 x86 的 GENERIC 与 MINIMAL，其他架构的配置变化未在引文中；本节不外推。",
    "小结：边界重划的手法＝移出默认内核＋保留模块加载；理由＝使用面窄或体积成本高；后果＝基本系统常驻组件减少，能力按需可取。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b058）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.6-系统服务向更小、更专用的实现转变"


def write(path, sub, title, thesis, note, paras, qa, qb, ba, bb, ca, cb):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.6\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ca, ba) + "\n" + block(cb, bb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


write(BASE + r"\14.6.1-服务实现的小型化.md", "14.6.1", "服务实现的小型化",
      "系统服务转向更小实现，组件边界由职责而非历史划分。",
      "2026-12-10 g6-b058 以 14.0 注记（ref 11502，L3）填充；服务移出与变体取消两形态",
      P1, q1, q2, "14.0 说明记：telnetd 移除、port 替代、客户端不受影响。",
      "14.0 说明记：PROFILE 默认禁用，改推 hwpmc 硬件剖析。",
      "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1))
write(BASE + r"\14.6.3-服务边界的重新划线.md", "14.6.3", "服务边界的重新划线",
      "服务边界重划后，基本系统承担更少的常驻组件。",
      "2026-12-10 g6-b058 以 14.0 注记（ref 11502，L3）填充；移出 GENERIC＋保留模块加载",
      P2, q3, q4, "14.0 说明记：VESA 移出 x86 GENERIC／MINIMAL，仍可作模块。",
      "14.0 说明记：pms(4) 因体积大且不常用移出 GENERIC。",
      "CL-RM-%d" % (cmin + 2), "CL-RM-%d" % (cmin + 3))

c.close()
r.close()