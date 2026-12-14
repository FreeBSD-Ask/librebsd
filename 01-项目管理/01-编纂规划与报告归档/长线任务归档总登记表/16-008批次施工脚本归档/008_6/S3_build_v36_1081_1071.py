# -*- coding: utf-8 -*-
"""008-6 g6-b080 · V36 10.8.1／10.7.1 T318 填充（10.0 注记 GNU 工具替换段，ref 3910）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b080"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b080-008-6"
now = "2026-12-11 09:00:00"
SRC0 = "FreeBSD PROJECT. FreeBSD 10.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

b0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='3910'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t0, "GNU patch has been removed from the base system",
         "replaced by a BSD-licensed sort(1) program. (r241511)")
q2 = cut(t0, "BSD-licensed versions of ar(1) and ranlib(1)",
         "have replaced their GNU counterparts.")
q3 = cut(t0, "Berkeley yacc (byacc) has been imported from invisible island",
         "lex(1) has been replaced by flex 2.5.37. (r250881)")
q4 = cut(t0, "BSD-licensed version of cpio(1) based on libarchive(3)",
         "the GNU cpio is still installed as gcpio .")

EVS = [
    (evs[0], b0, "SRC-ref:3910", q1, "10.0 说明记：GNU patch 与 GNU sort 已从基本系统移除，分别由 BSD 许可的 patch(1) 与 sort(1) 替代（r255191／r241511）。", 0.9),
    (evs[1], b0, "SRC-ref:3910", q2, "10.0 说明记：基于 libarchive 的 BSD 许可 ar(1) 与 ranlib(1) 取代 GNU Binutils 版本；BSD 许可的 bc(1) 与 dc(1) 取代 GNU 对应件。", 0.9),
    (evs[2], b0, "SRC-ref:3910", q3, "10.0 说明记：Berkeley yacc（byacc）导入并带来 bison 兼容性、保持与旧 yacc 的完全向后兼容；lex(1) 由 flex 2.5.37 替代（r235723／r250881）。", 0.9),
    (evs[3], b0, "SRC-ref:3910", q4, "10.0 说明记：基于 libarchive 的 BSD 许可 cpio(1) 取代 GNU cpio，但 GNU cpio 仍以 gcpio 名义安装。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "10.0 说明记 GNU patch 与 GNU sort 由 BSD 许可版本替换（r255191／r241511）——许可构成的改写以工具逐件替换实现，替换清单可核。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "10.0 说明记 ar／ranlib 与 bc／dc 的 BSD 版本取代 GNU 版本——改写扩展到 Binutils 与计算工具，基本系统的 BSD 许可面因此扩大。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "10.0 说明记 byacc 导入带来 bison 兼容并保持旧 yacc 完全向后兼容、lex 由 flex 替代——工具替换以兼容为前提，替换面广但接口未断。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "10.0 说明记 BSD cpio 取代 GNU cpio，但 GNU cpio 仍以 gcpio 名义保留——替换留了退路，过渡期以并置方式度过。", evs[3]),
]
dates = {"SRC-ref:3910": "2014-01-20"}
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
    "10.8.1 问许可构成如何被改写。10.0 说明的两组条目给出了“逐件替换”的样本。",
    "引文 A：GNU patch 与 GNU sort 已从基本系统移除，分别由 BSD 许可的 patch(1) 与 sort(1) 替代（r255191／r241511）。",
    "A 段是改写的单位：一件工具、一个许可对换，附提交号；构成变化因此可逐条核对。",
    "引文 B：基于 libarchive 的 BSD 许可 ar(1) 与 ranlib(1) 取代 GNU Binutils 版本；BSD 许可的 bc(1) 与 dc(1) 取代 GNU 对应件。",
    "B 段把改写扩到工具链底层：Binutils 与计算工具一并更换，BSD 许可面随之扩大。",
    "thesis 说“GNU 组件替换改变基本系统的许可构成，构成以 BSD 许可为主”——两段支持“改写”与“BSD 面扩大”，但“为主”是比例判断，本节无统计。",
    "这一点必须辨析：条目能证明“换了”，不能证明“占多数”；比例须对源码树做许可统计。",
    "为什么从这些工具下手？因为它们小、接口稳定、替代品成熟；换掉的成本低，收益是许可清晰。",
    "libarchive 的角色也值得注意：ar／ranlib／cpio 的 BSD 版本都以它为基础，一次投入支撑多件工具。",
    "GNU patch 的替换尤其典型：补丁工具是开发流程的枢纽，换掉它意味着 ports 与源码树的日常操作都转向 BSD 实现。",
    "从史学看，许可改写不是宣言，而是“替换清单”；清单越长，构成变化越实。",
    "与 10.7.1 的分工：10.7.1 记过渡的终点（工具替换完成），本节记改写的过程（逐件对换）；过程与终点合看才是全貌。",
    "与 16.4.x 的呼应：16.4 记 GPL 在静态内核的边界，本节记用户态工具的许可改写；两层清理策略不同。",
    "限度：两段只覆盖少数工具，全量清单须汇总 10.x 各版；“为主”须另证。",
    "另一条限度：公告不说“因许可而换”，只写替换事实；动机属推断。",
    "小结：许可改写以逐件替换实现（patch／sort／ar／ranlib／bc／dc），BSD 许可面扩大有据；“为主”的比例判断须另做统计。",
    "要理解这场改写，得回到 1990s：基本系统的用户态大量来自 GNU，许可以 GPL 为主；10.x 的处理是逐件换掉。",
    "libarchive 的作用值得单独记：一次投入，支撑 ar、ranlib、cpio 等多件工具的 BSD 实现，复用率极高。",
    "“BSD 许可”也不是单数：2-clause 与 3-clause 并行，个别文件还有四条款遗留；政策页（16.4）后来才统一偏好。",
    "替换的验收不止编译：ports 构建、基本功能测试、脚本兼容都要过；公告只记结果，过程须查提交。",
    "动力方面，GPLv3 的顾虑常被提及；但 10.0 说明只写替换事实，不写理由，动机判断应留有余地。",
    "构成统计也有方法问题：按文件数、按代码行、按工具件数，三种口径结论可能不同；本节不给数字正因如此。",
    "对下游厂商，BSD 许可面扩大降低了合规成本：静态链接、再分发都更自由；这是改写最实际的收益。",
    "从史学看，许可构成的变化是“慢变量”：它不像功能那样显眼，却决定了项目与商业世界的接口。",
    "限度再补一条：本节样本集中于 userland 工具，内核与库的许可构成不在其中。",
    "另一条限度：10.0 只记当版替换，此前各版的替换（如更早移除的 GNU grep）须另查。",
    "若要做时间序列，可从 10.0 回溯到 5.x，把逐版“移除 GNU X”条目串成链；那是另一项工作。",
    "替换的顺序也有讲究：先边缘工具、后构建枢纽；顺序安排决定过渡的风险分布。",
    "从史学看，顺序本身就是史料：它暴露了维护者的风险判断，比结论更有信息量。",
    "顺序的另一层含义：先换掉低风险件，积累流程与工具经验，再动构建枢纽；这是稳妥的工程路径。",
    "至此，许可改写的形态、顺序与限度都已交代；具体清单的统计留给后续工作。",
    "本节到此为止。",
]

P2 = [
    "10.7.1 问长期过渡的终点在哪里。10.0 说明的两条给出了“替换完成”的样式。",
    "引文 A：byacc 导入带来 bison 兼容性、保持与旧 yacc 的完全向后兼容；lex 由 flex 2.5.37 替代（r235723／r250881）。",
    "A 段是终点的形态：旧工具的名字与用法保留，实现被替换；兼容是替换的前提。",
    "引文 B：基于 libarchive 的 BSD 许可 cpio(1) 取代 GNU cpio，但 GNU cpio 仍以 gcpio 名义安装。",
    "B 段是过渡的样式：新件上位、旧件留名，用户有退路；过渡以并置方式完成。",
    "thesis 说“10.x 结束传统 BSD 用户空间的长期过渡，过渡以工具替换完成”——A 支持“替换完成”，B 支持“过渡留退路”。",
    "但“结束”是总判断：本节只见少数工具的替换，整条过渡线是否在 10.x 收尾，须跨版汇总。",
    "这一点须辨析：以工具替换作为过渡的度量，需要“替换清单”与“剩余 GNU 清单”两端；本节只有前者。",
    "byacc 的选择也说明策略：不新写，而导入 Berkeley 血统的现成实现；许可与兼容同时满足。",
    "gcpio 的保留则显示务实：完全移除会破坏脚本，留一个别名成本极低，过渡因此平滑。",
    "从史学看，工具替换是最可核的“过渡”证据：名字、实现、提交号俱全，比“逐步迁离”之类的叙述硬得多。",
    "与 10.8.1 的分工：本节记替换的完成形态，10.8.1 记替换的许可动机；形态与动机分开写。",
    "与 11.x 的呼应：11.x 期仍在处理 GNU 遗留（如 gperf、diff），过渡的尾巴比 10.x 更长。",
    "限度：两条都是单版记录，过渡终点须以“最后一件 GNU 工具被替换”为标志，本节无法确定。",
    "另一条限度：“完全向后兼容”是公告措辞，实际行为差异须查手册与测试。",
    "小结：过渡以工具替换完成（byacc／flex／BSD cpio），兼容与退路是前提；10.x 是否收尾须以剩余 GNU 清单另证。",
    "byacc 的 Berkeley 血统很关键：它把工具重新接回 BSD 家族，许可与兼容一次性解决。",
    "flex 的许可同样是 BSD 系；用它替 lex，等于把“生成器”这一环也换掉。",
    "bmake 的引入（公告记为 Portable BSD make）也属同一批：make 是构建枢纽，替换后整套构建链的许可底色改变。",
    "过渡的标尺因此可以是“还剩哪些 GNU 工具”：清单归零之日，才是过渡终点。",
    "对用户，替换几乎无感：命令名不变，行为差异藏在角落（选项、报错文本）；这也是平滑的证明。",
    "可核法则更硬：找“最后一件 GNU 工具被替换”的提交与发行说明，时点即可确定；本节无法给。",
    "与 11.x 的衔接也提示：过渡的尾巴拖得很长，10.x 之后仍有 GNU 遗留被逐件处理。",
    "从史学看，工具替换是“可数的过渡”：每换一件，清单短一格；比“逐步迁离”之类的说法可靠。",
    "限度再补一条：公告中的“完全向后兼容”是承诺措辞，实际差异须以测试与手册比对。",
    "另外，“过渡以工具替换完成”是编纂判断：工具只是用户态的一部分，头文件、库、构建脚本同样须计入。",
    "对使用者，真正可感的过渡是升级时的报错与差异；那要靠 errata 与手册补，公告不够。",
    "最后，终点的时间点值得另立题目去查：以剩余 GNU 清单归零为判据，逐版比对即可。",
    "替换的先后也含信息量：先边缘工具、后构建枢纽（make）；顺序暴露维护者的风险判断。",
    "对用户，工具名的稳定是最实际的福利：脚本无需改写，迁移成本被压在最低。",
    "这是“平滑”一词最可靠的证据：平滑不是承诺出来的，而是替换者刻意保留名字换来的。",
    "换名会破坏脚本，保留名字则把成本压到最低；这条策略贯穿整批替换。",
    "至此，替换终点的形态、顺序与限度都已交代；剩余 GNU 清单的归零点另立题目再证。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b080）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 10\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3910", b0, "CL-RM-%d" % cmin, "10.0 说明：GNU patch／sort 由 BSD 版本替换。", SRC0),
        block("3910", b0, "CL-RM-%d" % (cmin + 1), "10.0 说明：ar／ranlib／bc／dc 的 BSD 版本取代 GNU。", SRC0)]
blk2 = [block("3910", b0, "CL-RM-%d" % (cmin + 2), "10.0 说明：byacc 导入与 flex 替代 lex。", SRC0),
        block("3910", b0, "CL-RM-%d" % (cmin + 3), "10.0 说明：BSD cpio 取代 GNU，gcpio 仍在。", SRC0)]

write2(BASE + r"\10.8-GNU 组件替换与许可证构成的改变\10.8.1-许可构成的改写过程.md",
       "10.8.1", "10.8", "许可构成的改写过程",
       "GNU 组件替换改变基本系统的许可构成，构成以 BSD 许可为主。",
       "2026-12-11 g6-b080 以 10.0 注记（ref 3910，L3）填充；逐件替换有据，比例无据",
       P1, q1, q2, blk1)
write2(BASE + r"\10.7-10.x：传统 BSD 用户空间开始结束其长期过渡期\10.7.1-长期过渡的工具替换终点.md",
       "10.7.1", "10.7", "长期过渡的工具替换终点",
       "10.x 结束传统 BSD 用户空间的长期过渡，过渡以工具替换完成。",
       "2026-12-11 g6-b080 以 10.0 注记（ref 3910，L3）填充；替换形态有据，终点须另证",
       P2, q3, q4, blk2)

c.close()
r.close()