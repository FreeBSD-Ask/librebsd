# -*- coding: utf-8 -*-
"""008-6 g6-b028 · V36 10.3.2 T318 填充（FreeBSD Handbook，ref 60／1819）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b028-008-6"
now = "2026-12-09 01:10:00"
SRC = ("The FreeBSD Documentation Project. FreeBSD Handbook[EB/OL]. (2024)[2026-12-09].")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(ref, bi, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id=? and block_index=?", [ref, bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref{ref}#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b028）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 10\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("60", "463", "FreeBSD provides two complementary", "from the network.")
b2, q2 = cut("1819", "59", "Almost every port is also provided as a pre-compiled", "ports from source.")
b3, q3 = cut("60", "534", "Dependencies could be different for a port", "from the Ports\nCollection.")

EVS = [
    ("EV-SUP-005636", "SRC-ref:60", b1, q1, "Handbook 记：FreeBSD 提供两套互补的第三方软件安装技术——Ports 从源码、packages 从预编译二进制；两者均可从本地介质或网络安装。", 0.85),
    ("EV-SUP-005637", "SRC-ref:1819", b2, q2, "Handbook 记：几乎每个 port 另提供预编译 package，可用 pkg install 一条命令安装，供不愿自行编译者使用。", 0.85),
    ("EV-SUP-005638", "SRC-ref:60", b3, q3, "Handbook 记：同一 port 在 HEAD 与季度分支的依赖可能不同，pkg 与 Ports 混用可能冲突——两者须在同一分支。", 0.85),
]
CLS = [
    ("CL-RM-499671", "FreeBSD Handbook 把包与 Ports 定义为两套互补技术：Ports 从源码安装，packages 从预编译二进制安装，两者均可从本地介质或网络取得——包与源码是两条并行路径。", "EV-SUP-005636"),
    ("CL-RM-499672", "Handbook 记几乎每个 port 都另提供预编译 package，可用 pkg install 一条命令安装——源码构建退为可选路径。", "EV-SUP-005637"),
    ("CL-RM-499673", "Handbook 记 pkg 与 Ports 混用时须在同一 ports 分支：HEAD 与季度分支的依赖可能不同，混用会导致依赖冲突——包与 Ports 的衔接落在分支治理。", "EV-SUP-005638"),
]

for ev, src, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2024-01-01", "year", conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自官方手册；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P = [
    "包与 Ports 的关系，在 Handbook 里有一句总纲：FreeBSD 提供两套互补的第三方软件安装技术——Ports Collection 从源码装，packages 从预编译二进制装；两种方法都可以从本地介质或网络装。",
    "“互补”与“两条路径”是这句话的关键词：10.x 之后的关系不是包取代 ports，而是包成为主路径、ports 保留为源码路径。thesis 说“关系重排”，重排的正是主次。",
    "第二段引文把关系写得更具体：几乎每个 port 也提供一个预编译 package，可用 pkg install 一条命令装；不想自己编译的人可以直接用包。这句 almost every port 说明包与 ports 是同一软件的两个形态，不是两套软件。",
    "“源码构建退为可选路径”因此有据：包覆盖几乎所有 port，用户默认装包；只有需要定制选项、或包未覆盖时，才走 ports。可选不是消失，而是从默认退为备选。",
    "第三段引文给出衔接环节的技术细节：同一 port 在 HEAD 与季度分支的依赖可能不同，pkg 与 Ports 混用可能冲突；若要并用，须让 ports 树与 pkg 在同一分支。",
    "这段是“衔接”的核心：包与 ports 不是两个独立世界，它们共享同一棵 ports 树，只是跟踪不同分支。分支对齐是治理问题，不是技术细节——错配的后果是依赖冲突。",
    "为什么会有季度分支？因为包要稳定，ports 树 HEAD 要前进；把两者分开，包可以按季度冻结，ports 可以继续开发。这一层 Handbook 未展开，本节按“季度分支”一句点到。",
    "与 10.3.1 的分工：10.3.1 记 10.0 移除旧工具、pkg 成为入口；本节记入口之后包与 ports 怎么分工。两节一前一后，合起来才是 10.3 的完整论证。",
    "与 13.x 及 15.x 的衔接：10.x 确立的“包主源码辅”关系，到 15.x 的 pkgbase 变成“基本系统也走包”；同一条线从第三方软件延伸到 base。这一层归第 15 章，本节只点到。",
    "限度：Handbook 是 13.1／12.3 时代的文档（ref 1819 摘要写明），不是 10.0 当时的文本；用它说明 10.x 确立的关系，须注意时间差。本节按“关系结构”引用，不把 2024 年的措辞当成 2014 年的原话。",
    "小结：包与 Ports 的关系重排，在 Handbook 里表现为三条：两套互补技术、几乎每个 port 都有包、pkg 与 Ports 须在同一分支。源码构建退为可选路径，而衔接的关键在分支治理。",
    "两套技术并列的写法也有历史：Handbook 不把包称为 ports 的替代，而称 complementary；措辞承认两条路径长期并存，这与 10.x 之后的实际格局一致。",
    "包覆盖 almost every port 这句话还暗示例外：少数 port 因许可或构建条件不提供包；这些例外就是源码路径的刚需场景。Handbook 不列例外，本节只指出存在。",
    "pkg install 一条命令与 make install 的对比，也是主次之分的具体表现：前者是默认动作，后者需要 ports 树、编译环境与时间。工具的门槛决定了默认路径。",
    "分支治理这一层还牵涉发布工程：季度分支由 portmgr 维护，pkg 仓库按分支构建；包与 ports 的对齐不是用户个人选择，而是发布流程的一部分。",
    "对用户而言，混用的风险常被低估：装一个 HEAD 的 port 再 pkg upgrade，可能把依赖换成季度版；Handbook 用 generally ill-advised 的措辞，语气比一般建议重。",
    "这条关系也解释了后来 pkgbase 的方向：如果第三方软件能统一到包，基本系统也能；10.x 的分工是 15.x 统一的伏笔。",
    "Handbook 的章节安排也印证主次：第 4 章先讲 pkg 管理包，再讲用 Ports 构建；顺序即默认顺序，先讲包、后讲源码，这一点常被忽略；章节顺序的用意正在于此。",
    "从 10.x 回看，这套分工并非一夜确立：10.0 移除旧工具后包才成为入口；Handbook 的措辞是后来固化的结果。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）/10.3-软件包管理由附属机制变为日常系统入口/"
p = BASE + "10.3.2-包与 Ports 树的衔接环节.md"
s = (fm("10.3.2", "10.3", "包与 Ports 的关系重排，源码构建退为可选路径。",
        "2026-12-09 g6-b028 以 FreeBSD Handbook（ref 60／1819，L3）填充")
     + "# 10.3.2 包与 Ports 树的衔接环节\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
     + block("60", b1, "CL-RM-499671", "Handbook 记：Ports 从源码、packages 从预编译二进制，两者互补。") + "\n"
     + block("1819", b2, "CL-RM-499672", "Handbook 记：几乎每个 port 另有预编译 package，可 pkg install。") + "\n"
     + block("60", b3, "CL-RM-499673", "Handbook 记：HEAD 与季度分支依赖不同，混用会冲突，须同分支。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", p.split("/")[-1], len(s))
if c is not None:
    c.close()
r.close()