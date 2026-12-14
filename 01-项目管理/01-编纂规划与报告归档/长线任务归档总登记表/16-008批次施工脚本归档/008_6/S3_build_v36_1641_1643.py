# -*- coding: utf-8 -*-
"""008-6 g6-b077 · V36 16.4.1／16.4.3 T318 填充（FreeBSD Licensing Policy，ref 3925，此前 0 引用）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b077"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b077-008-6"
now = "2026-12-10 19:00:00"
SRC5 = "FreeBSD PROJECT. FreeBSD Licensing Policy[EB/OL].[2026-12-09]."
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
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(4):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

b5, t5 = r.execute("select id, block_content from fulltext_blocks where reference_id='3925'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t5, "For example, code in the static part of the GENERIC kernel",
         "Code with these licenses may be used in pre-compiled modules, however.")
q2 = cut(t5, "In addition, project policy requires that code licensed under some non-BSD licenses",
         "compilation must be conditional or disabled by default.")
q3 = cut(t5, "The FreeBSD Project makes use of both explicit licenses",
         "is preferred.")
q4 = cut(t5, "New licenses require the approval of core@FreeBSD.org",
         "than standard ones.")

EVS = [
    (evs[0], b5, "SRC-ref:3925", q1, "许可政策页记：GENERIC 内核静态部分须以 BSD 或实质相似许可发布；GPL、APSL、CDDL 等许可的软件不得编入静态 GENERIC 内核，但可用于预编译模块。", 0.9),
    (evs[1], b5, "SRC-ref:3925", q2, "许可政策页记：项目政策要求某些非 BSD 许可的代码须置于仓库特定区段，部分许可的编译须设条件或默认关闭。", 0.9),
    (evs[2], b5, "SRC-ref:3925", q3, "许可政策页记：项目并用显式许可（逐文件复制许可全文）与分离许可（以标签指定），并偏好仅用 SPDX 标识（不复制全文）。", 0.9),
    (evs[3], b5, "SRC-ref:3925", q4, "许可政策页记：新许可须经 core@FreeBSD.org 批准方可进入主仓库；历史上非标准许可带来的问题多于标准许可。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "许可政策以静态 GENERIC 与预编译模块划界：GPL 类代码不得入静态内核、可用于模块——“范围”以编译形态界定，而非以组件名。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "许可政策要求非 BSD 代码置于特定区段、部分许可默认不编译——清理范围在政策层有可执行的区段与开关。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "许可政策并用显式与分离两种标记、偏好仅 SPDX 标识——清理后的许可构成为可机读的标识集合，可在政策页核对。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "许可政策记新许可须 core 批准、非标准许可问题更多——许可构成的守门在治理层，构成变化因此可追溯。", evs[3]),
]
dates = {"SRC-ref:3925": "2026-12-09"}
if not SKIP_DB:
    for idx, (ev, bid, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
                   dates[src], "day", conf, now, now])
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
    "16.4.1 问 GPL 遗留的清理范围。许可政策页用编译形态给出了边界。",
    "引文 A：GENERIC 内核静态部分须以 BSD 或实质相似许可发布；GPL、APSL、CDDL 等许可的软件不得编入静态 GENERIC 内核，但可用于预编译模块。",
    "A 段是范围的核心：不是“不许存在”，而是“不许静态编入内核”；模块形态仍可容纳。",
    "引文 B：某些非 BSD 许可的代码须置于仓库特定区段，部分许可的编译须设条件或默认关闭。",
    "B 段把范围落到仓库结构：区段＋开关，政策因此可执行。",
    "thesis 说“GPL 遗留的清理限于基本系统，清理范围逐件公布”——A、B 支持“限于基本系统”与“范围可界定”，但“逐件公布”在政策页上没有。",
    "这一点必须辨析：政策页给的是规则，不是清单；逐件名单要到提交历史或发行说明里找。",
    "以编译形态划界的做法很聪明：静态内核的许可最敏感（分发二进制即分发内核），模块可分离处理。",
    "这也解释了为何 GPL 驱动能以模块形式长期存在：约束落在“静态链接”，而非“能否使用”。",
    "“特定区段”的写法则把许可与目录结构绑定：读到某目录，就知许可类别；这是空间化的治理。",
    "对开发者，规则清晰：新代码想进静态内核，许可必须合格；不合格则改模块或改写。",
    "从史学看，GPL 清理不是一次性运动，而是持续的政策执行；每一次“不得编入”的判定都在重划边界。",
    "与 10.8.x 的呼应：10.8 记 2014—2016 的许可构成改写，本节记 16.x 的进一步清理；两段同一政策的不同阶段。",
    "与 16.4.2 的分工：16.4.2 问替换与重写的手段，本节问范围；手段决定工期，范围决定对象。",
    "限度：政策页不含具体组件清单与时间表；“逐件公布”须另找材料。",
    "另一条限度：政策文本是当前版本，历史上的边界变化须比对旧版政策页。",
    "小结：清理范围以编译形态划定——静态 GENERIC 须 BSD 类，GPL 类不得静态编入、可作模块；区段与编译开关是可执行手段，逐件清单不在政策页。",
    "“实质相似许可”一语值得解释：BSD、MIT、ISC 一类宽松许可通常被视为相似；判断标准是义务强度，不是文本相似度。",
    "模块化的技术理由也清楚：模块可单独分发与替换，GPL 义务不触及内核主体的分发；形态差异带来义务差异。",
    "区段的实例可举 CDDL：ZFS 以 CDDL 进入基本系统，靠的正是“非静态内核”的通道；这是规则允许的边界案例。",
    "从可核性看，政策条目能逐条对照源码树：哪些目录属特定区段、哪些编译开关默认关闭，都可查。",
    "范围还有时间维度：GPL 组件在基本系统内逐步减少，清理是长期过程，不是单次动作。",
    "“清理”一词容易被误读为消灭许可多样性；更准确的说法是压缩 GPL 面、保留合规的多样性。",
    "对用户，许可结构影响再分发：静态内核的许可是最敏感的一环，模块化把风险切小。",
    "对下游厂商，这条边界决定了产品化路径：不能静态链 GPL 到内核，但可分发 GPL 模块并附源码。",
    "限度再补一条：政策页不含 GPL 组件的存量清单与逐版变化，须另做源码审计。",
    "本节能给的结论因此是规则层：什么能进、什么不能进、进了放哪里。",
    "清单层与规则层分开写，才不会把政策当执法记录。",
    "换句话说，政策页回答“应当”，源码树回答“实际”。",
]

P2 = [
    "16.4.3 问清理后的许可构成。许可政策页的两段给出了构成的骨架。",
    "引文 A：项目并用显式许可（逐文件复制许可全文）与分离许可（以标签指定），并偏好仅用 SPDX 标识（不复制全文）。",
    "A 段是构成的技术形态：许可从“文件里的长文”变为“可机读的标识”，构成因此可统计。",
    "引文 B：新许可须经 core 批准方可进入主仓库；历史上非标准许可带来的问题多于标准许可。",
    "B 段是构成的治理形态：入口收紧，标准许可（尤其 BSD-2-Clause）成为默认。",
    "thesis 说“清理后基本系统以 BSD 许可为主，构成可在许可页核对”——B 支持“以 BSD 为主”的方向，A 支持“可核对”。",
    "但“为主”是比例判断；政策页给的是偏好与守门，不给比例数字。",
    "这一点须辨析：偏好 BSD-2-Clause 不等于全树都是 BSD-2-Clause；树里仍有 CDDL（ZFS）、Apache（LLVM 例外）等。",
    "SPDX-only 的偏好还有一个隐含效果：许可信息可被工具扫描，构成统计从人工清点变为机器可读。",
    "对下游，标识化降低了合规成本：不必逐文件读全文，查标识即可；这是许可治理的现代化。",
    "新许可须 core 批准这一条，则把“构成变化”变成治理事件：每加一种许可，都要留下决策记录。",
    "从史学看，许可构成是最能体现“项目自我定义”的数据：它决定了谁能用、怎么用、能否再分发。",
    "与 16.4.1 的分工：16.4.1 问清理范围（哪些不能进），本节问清理后的构成（剩下什么、怎么标）。",
    "与 10.8.3 的呼应：10.8.3 记许可治理的长期效果，本节记 16.x 的构成形态；长期效果须以本节形态为据。",
    "限度：政策页不含构成比例与逐目录统计；比例须另做扫描。",
    "另一条限度：政策页无日期版本信息（页面当前版），构成的时间变化不可直接从此页读出。",
    "小结：清理后的构成＝BSD-2-Clause 为默认、SPDX 标识为技术形态、core 批准为治理入口；比例与逐目录构成须另扫。",
    "SPDX 标识的推广不是 FreeBSD 独有：Linux 内核等同期项目也转向标识化；这是行业级的合规基础设施。",
    "显式许可有其历史理由：早期 BSD 许可逐文件复制全文，冗长但自足；分离许可用标签替代，减少冗余。",
    "两种形态并存也有代价：标签错写、全文与标签不一致，都会造成合规风险；政策因此要求一致性。",
    "core 批准的门槛看似低频，却关键：它把“新增许可”变成需要论证的治理事件，避免许可碎片化。",
    "“构成可核对”可分三层：政策层（偏好与守门）、标识层（SPDX）、工具层（扫描器）；三层齐备才可自动化。",
    "BSD-2-Clause 与 BSD-3-Clause 的差别也值得一提：后者多一条背书条款，影响宣传使用；政策选 2-Clause 是更宽松的一侧。",
    "对下游，标识化最直接的好处是自动生成 NOTICE 与合规清单；这降低了分发成本。",
    "从史学看，许可是法律文本，构成变化反映项目的法律策略；它比代码变化更慢，也更难逆转。",
    "限度再补一条：政策页无版本日期，无法据此判断构成变化发生在哪一版。",
    "若要做时间序列，须取各版源码树的 SPDX 统计，与政策页逐年对照；那是另一项工程。",
    "在没有统计之前，本节只把“以 BSD 为主”记为方向性判断，并守住这个措辞。",
    "这也是本书对“比例类断言”的一贯态度：没有统计就降格为方向，不写成定数。",
    "至此，许可构成的骨架与限度已交代完；它是 16.4 三节的收束点，也是 16.8“未定形态”的前置。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b077）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第16章-FreeBSD 16.x：基本系统重新定义自身（2026–）\16.4-GPL 遗留在基本系统中的进一步清理"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 16\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3925", b5, "CL-RM-%d" % cmin, "许可政策：静态 GENERIC 须 BSD 类，GPL 类不得静态编入。", SRC5),
        block("3925", b5, "CL-RM-%d" % (cmin + 1), "许可政策：非 BSD 代码须置特定区段、编译可默认关闭。", SRC5)]
blk2 = [block("3925", b5, "CL-RM-%d" % (cmin + 2), "许可政策：显式／分离许可并用，偏好 SPDX 标识。", SRC5),
        block("3925", b5, "CL-RM-%d" % (cmin + 3), "许可政策：新许可须 core 批准。", SRC5)]

write2(BASE + r"\16.4.1-GPL 遗留的清理范围.md",
       "16.4.1", "16.4", "GPL 遗留的清理范围",
       "GPL 遗留的清理限于基本系统，清理范围逐件公布。",
       "2026-12-10 g6-b077 以许可政策页（ref 3925，L3）填充；范围为政策规则，逐件清单无据",
       P1, q1, q2, blk1)
write2(BASE + r"\16.4.3-清理后的许可构成.md",
       "16.4.3", "16.4", "清理后的许可构成",
       "清理后基本系统以 BSD 许可为主，构成可在许可页核对。",
       "2026-12-10 g6-b077 以许可政策页（ref 3925，L3）填充；偏好与形态有据，比例无据",
       P2, q3, q4, blk2)

c.close()
r.close()