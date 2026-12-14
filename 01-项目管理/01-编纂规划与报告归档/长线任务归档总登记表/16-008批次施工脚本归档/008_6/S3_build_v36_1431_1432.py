# -*- coding: utf-8 -*-
"""008-6 g6-b056 · V36 14.3.1／14.3.2 T318 填充（14.0 注记 ref 11502 ABI 与版本序列段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b056"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b056-008-6"
now = "2026-12-09 22:20:00"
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


q1 = cut("In order to facilitate ABI compatibility of stable branches,",
         "This will facilitate increases to the size of the kernel set, MAXCPU .")
q2 = cut("The state of the arm64 linux(4) ABI was brought to parity with the amd64 linux(4) ABI.",
         "ccc510b46340 , 9931033bbfbe")
q3 = cut("The release distribution to which these release notes apply represents a point along the 14-STABLE development branch",
         "between 13.2-RELEASE and the future 14.1-RELEASE.")
q4 = cut("The release distribution to which these release notes apply represents the latest point along the 14-STABLE development branch",
         "since 14-STABLE was created.")

EVS = [
    (evs[0], "14.0 说明记：为便利 stable 分支的 ABI 兼容性，CPU affinity 系统调用现更能容忍小于内核所用尺寸的 CPU 集，此举将便于扩大内核集 MAXCPU 的规模。", 0.9),
    (evs[1], "14.0 说明记：arm64 的 linux(4) ABI 状态已与 amd64 的 linux(4) ABI 对齐（提交 ccc510b46340、9931033bbfbe）。", 0.9),
    (evs[2], "14.0 说明记：本说明所适用的发行版位于 14-STABLE 开发分支上 13.2-RELEASE 与未来 14.1-RELEASE 之间的一个点。", 0.9),
    (evs[3], "14.0 说明记：本说明所适用的发行版代表 14-STABLE 开发分支自创建以来的最新点。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 CPU affinity 系统调用为 stable 分支 ABI 兼容而容忍更小的 CPU 集，且明确说明此举便于扩大 MAXCPU——ABI 兼容靠“放宽旧接口”而非“冻结新能力”维持。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 说明记 arm64 的 linux(4) ABI 与 amd64 对齐——跨架构 ABI 一致性以对齐方式推进，架构差异在兼容层被抹平。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记自身定位于 13.2-RELEASE 与未来 14.1-RELEASE 之间的一个点——发行序列以“上一版／下一版”两端定位，序列本身即连续性证据。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记自身代表 14-STABLE 自创建以来的最新点——同一分支的持续存在与最新点表述，构成连续性的直接文本证据。", evs[3]),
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
    "14.3 讲历史平台退出不再影响主体系统连续性；14.3.1 问这种解耦靠什么维持。14.0 的说明给了 ABI 层面的两条线索。",
    "引文 A：为便利 stable 分支的 ABI 兼容性，CPU affinity 系统调用现更能容忍小于内核所用尺寸的 CPU 集，此举将便于扩大内核集 MAXCPU 的规模。",
    "这一段的方法很值得玩味：为了让旧二进制继续跑在新内核上，接口不是收紧而是放宽——旧调用方式被接受，新能力在后台扩张。",
    "引文 B：arm64 的 linux(4) ABI 状态已与 amd64 的 linux(4) ABI 对齐。",
    "B 段是另一种解耦：跨架构的兼容层以“对齐”方式推进，架构差异被抹平在 ABI 层面，应用无需感知底层平台。",
    "thesis 说“解耦以 ABI 与包仓库维持”——两段都支持 ABI 一侧；包仓库一侧本节无直接引文，须在辨析中说明。",
    "严格说，本节能证的是“ABI 兼容作为连续性的技术手段”；包仓库的作用要靠 14.x 其他小节（包管理、pkgbase）补证。",
    "A 段的措辞“more tolerant”很关键：它不是“保持兼容”的静态承诺，而是主动放宽；兼容性是被持续维护的动作，不是一次性的声明。",
    "为什么放宽比冻结更可取？因为冻结会锁死 MAXCPU 等规模参数；放宽旧接口则让新规模与旧二进制并存，连续性因此不必以停滞为代价。",
    "B 段的对齐则是横向的：同一代 ABI 在不同架构上取同一形状，用户迁移架构时行为不变；这与纵向的版本兼容互为补充。",
    "对平台退出而言，这两条意味着：即使某个架构退出，ABI 层面的兼容承诺仍按分支延续，主体系统的连续性不被架构变动打断。",
    "与 14.3.3 的分工：14.3.3 记退出的公告与缓冲（时间维度），本节记解耦的技术手段（兼容维度）。",
    "与 14.3.2 的分工：本节记机制，14.3.2 记证据（版本序列）。",
    "限度：两段均为发行说明的技术条目，不含兼容性测试的覆盖范围；ABI 兼容是否真的“无感”，须以测试与实测为准。",
    "小结：解耦的 ABI 一侧靠“放宽旧接口＋跨架构对齐”两条手段维持；包仓库一侧本节无据，留待他节补证。",
]

P2 = [
    "14.3.2 问连续性的经验证据在哪里。14.0 说明的开篇自述给了一种很朴素的证据形态：版本序列。",
    "引文 A：本说明所适用的发行版位于 14-STABLE 开发分支上 13.2-RELEASE 与未来 14.1-RELEASE 之间的一个点。",
    "引文 B：本说明所适用的发行版代表 14-STABLE 开发分支自创建以来的最新点。",
    "两段合看，说明把自己放进了一条序列：上一版（13.2）、下一版（14.1）、分支起点（14-STABLE 创建）三个参照点，定位出一个确定的位置。",
    "thesis 说“14.1 至 14.5 的连续发行构成连续性证据，证据按版本序列排列”——14.0 说明的这两段正是序列证据的模板。",
    "但要注意：14.0 说明本身只提供 13.2 与 14.1 两个邻点，14.1 至 14.5 的序列要到各版说明合看才成立；本节引用的是证据形态，不是整条链。",
    "“最新点”的表述还隐含一个前提：分支在持续接收提交；没有提交，就没有“最新”。这说明连续性是活动的事实，不是文本的自我声明。",
    "从史料学看，版本序列是弱证据也是硬证据：弱在它只证明“存在”，硬在它可逐点核对——每一版的日期、提交号、说明都可回查。",
    "A 段的“future 14.1-RELEASE”也值得记：说明在写就时把未来版本作为参照，等于预先承诺了序列的延续；承诺后来兑现，序列才完整。",
    "对读者，这种自述式定位提供了一条核验路径：拿相邻两版的说明对读，就能看出主体系统在版本间的变化与不变。",
    "对编纂者，这也是为什么本节不引“连续性”的抽象论断，而引版本序列的自述：抽象论断无出处，自述定位有文本。",
    "与 14.3.1 的分工：14.3.1 记解耦机制，本节记序列证据；机制解释“为什么不断”，证据显示“确实没断”。",
    "与 14.1.3 的呼应：制度标记给终止时点，本节给延续证明；一停一续，共同构成 14.x 的完整时间叙事。",
    "限度：版本序列只证明发行节奏的延续，不证明每个平台都被持续支持；平台层面的连续性仍须逐项核对。",
    "小结：连续性的经验证据＝版本序列的自述定位（上一版／下一版／分支起点）＋“最新点”所隐含的持续提交；证据可逐点回查，但不覆盖平台层面。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(cid, abstract):
    return ("<!-- DOC_MINE: ref11502#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b056）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.3-历史平台退出不再影响主体系统连续性"


def write(path, sub, title, thesis, note, paras, qa, qb, ba, bb, ca, cb):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 14\nsection: 14.3\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + block(ca, ba) + "\n" + block(cb, bb) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


write(BASE + r"\14.3.1-退出与连续的解耦.md", "14.3.1", "退出与连续的解耦",
      "平台退出不再扰动主体连续性，解耦以 ABI 与包仓库维持。",
      "2026-12-09 g6-b056 以 14.0 注记（ref 11502，L3）填充；ABI 侧两条手段，包仓库侧留待他节",
      P1, q1, q2, "14.0 说明记：CPU affinity 调用为 stable 分支 ABI 兼容而容忍更小 CPU 集，便于扩大 MAXCPU。",
      "14.0 说明记：arm64 linux(4) ABI 与 amd64 对齐。",
      "CL-RM-%d" % cmin, "CL-RM-%d" % (cmin + 1))
write(BASE + r"\14.3.2-连续性的经验证据.md", "14.3.2", "连续性的经验证据",
      "14.1 至 14.5 的连续发行构成连续性证据，证据按版本序列排列。",
      "2026-12-09 g6-b056 以 14.0 注记（ref 11502，L3）填充；自述定位＝序列证据模板",
      P2, q3, q4, "14.0 说明记：本版位于 13.2-RELEASE 与未来 14.1-RELEASE 之间。",
      "14.0 说明记：本版代表 14-STABLE 自创建以来最新点。",
      "CL-RM-%d" % (cmin + 2), "CL-RM-%d" % (cmin + 3))

c.close()
r.close()