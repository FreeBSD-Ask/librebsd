# -*- coding: utf-8 -*-
"""008-6 g6-b025 · V36 15.2.3 / 15.8.1 T318 填充（2023 FreeBSD Journal 容器镜像文，ref 1982）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b025-008-6"
now = "2026-12-08 23:00:00"
SRC = ("RABSON D. FreeBSD container images[J]. FreeBSD Journal, 2023(Nov/Dec)."
       "[2026-12-08].")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(bi, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='1982' and block_index=?", [bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref1982#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b025）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 15\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("25", "Currently, this consists of many packages", "commonly used utilities.")
b2, q2 = cut("28", "Ideally, as well as hosting pkgbase package sets", "such as docker.io.")
b3, q3 = cut("27", "Initially, I included support for the alpha.pkgbase.live", "there was no publicly available pkgbase repository.")
b4, q4 = cut("28", "Even though I can build im-", "supported by the FreeBSD project.")

EVS = [
    ("EV-SUP-005624", b1, q1, "2023 文章记：pkgbase 把 base.txz 细分为许多单库／单工具包，加 FreeBSD-runtime 与 FreeBSD-utilities 两个较大包。", 0.9),
    ("EV-SUP-005625", b2, q2, "文章主张 FreeBSD 项目除托管 pkgbase 包集合外，还应构建容器镜像或托管／发布镜像仓库（如 docker.io）。", 0.9),
    ("EV-SUP-005626", b3, q3, "文章记：早期用 alpha.pkgbase.live 仓库扩展镜像，该项目失去资助后一度无公开 pkgbase 仓库。", 0.9),
    ("EV-SUP-005627", b4, q4, "文章记：即便包来自 FreeBSD 包仓库，自建镜像仍不被项目签名或支持，可信度是问题。", 0.9),
]
CLS = [
    ("CL-RM-499659", "2023 年《FreeBSD Journal》记 pkgbase 把传统 base.txz 细分为许多单库／单工具包，加 FreeBSD-runtime 与 FreeBSD-utilities 两个较大包——发行单位由 tarball 变为包集合。", "EV-SUP-005624"),
    ("CL-RM-499660", "同文主张 FreeBSD 项目应在托管 pkgbase 包集合之外，构建 FreeBSD 容器镜像或托管／发布镜像仓库——集合化的方向指向按需组合的交付物。", "EV-SUP-005625"),
    ("CL-RM-499661", "同文记 alpha.pkgbase.live 仓库因失去资助而停摆，一段时间内无公开 pkgbase 仓库——独立生命周期存在供给渠道风险。", "EV-SUP-005626"),
    ("CL-RM-499662", "同文记自建镜像即便使用 FreeBSD 包仓库的包，也不被项目签名或支持——独立生命周期存在信任与背书风险。", "EV-SUP-005627"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:1982", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2023-11-01", "month", conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1523 = [
    "包化让基本系统有了独立生命周期，也带来新的风险。2023 年《FreeBSD Journal》一篇讲容器镜像的文章，把风险说得具体：作者早期用 alpha.pkgbase.live 仓库扩展镜像，后来该项目失去资助，一度没有公开的 pkgbase 仓库。",
    "这段的风险不是软件出错，而是分发渠道消失。基本系统包若只依赖一个实验仓库，仓库停摆就等于包集合不可得；独立生命周期的好处（不随发行版同锁）在这里变成坏处（依赖单一供给方）。",
    "第二段引文给出另一层风险：即使能从 FreeBSD 包仓库取包，作者自建的镜像仍不被项目签名或支持，用户没有理由信任。可信度因此成为独立生命周期的第二道坎：包在，签名与背书不在。",
    "两条合看，风险有两类：供给风险（仓库存续）与信任风险（签名与支持）。前者是运营问题，后者是治理问题；文章把两类写成个人经历，比抽象讨论更有说服力。",
    "thesis 说“风险由元数据校验吸收”，2023 年的材料只走到一半：pkg 的元数据能记录装了什么、能校验包完整性，但不能替项目背书。校验吸收的是“装错”，吸收不了“没人负责”。本节因此把风险分为可校验与不可校验两层。",
    "这与 15.2.1 的“独立性”互为表里：独立性越高，越依赖仓库与签名的基础设施；基础设施一旦不稳，风险直接落到用户。包化不是把风险消灭，而是把风险从发行周期转移到分发链。",
    "与 15.2.2 的分工：15.2.2 记季度与最新两套仓库并存的解耦策略，本节记解耦带来的风险；两节一正一反。15.2.1 记独立性本身，三节合看才是完整论证。",
    "文章还提到 pkg 元数据存在 sqlite 数据库、不支持可复现构建；这是第三层风险：同一包集合重装两次，元数据可能不同。可复现性因此也是元数据校验要面对的问题，虽然文章没有给出解法。",
    "限度：文章是 2023 年一位开发者的实践报告，不是官方风险评估；仓库现状在 2025 年已有变化（15.0 定义 FreeBSD-base 仓库），须以 15.0 注记为准。本节只按文章记“资助中断、无公开仓库、未签名不受支持”三项事实。",
    "小结：独立生命周期的风险，在 2023 年的文章里有两条实证：实验仓库因失去资助而消失，以及自建镜像不被项目签名或支持。前者是供给风险，后者是信任风险；元数据校验能吸收前者的一部分，吸收不了后者。",
    "供给风险的教训还可以推到更早：pkgbase 从 2015 年启动，十年间长期靠零散赞助；实验仓库停摆只是这条长线上的一个断点。文章写 for a while，说明停摆不是瞬间，而是持续了一段时间。",
    "信任风险的解法不是技术，而是制度：镜像要由项目签名、进入官方仓库、获得支持声明。文章把 hosting an image registry 与 public repository 并列，正是在提制度方案，而不是加密方案。",
    "pkg 元数据的边界也值得说清：它能记录包名、版本、校验和，能验证“这个包没坏”，但不能验证“这个包由谁背书”。前者是完整性，后者是真实性；独立生命周期最缺的是后者。",
    "sqlite 元数据不可复现这一点，与 15.6 的可复现构建主题相连：包化把构建产物变成包，包元数据却带时间戳，复现性因此多了一道障碍。这条线归 15.6，本节只点到。",
    "对用户而言，两类风险的表现不同：供给风险表现为“装不上”，信任风险表现为“不敢装”。前者可以换仓库，后者只能等项目背书；文章作者是 1994 年起的 committer，这让两句更像自陈而非抱怨。",
]

P1581 = [
    "包化改变的不只是安装方式，还有发行版这个词的含义。2023 年那篇文章从容器镜像角度写出这一点：pkgbase 把传统的 base.txz 细分，现有包集合由许多单库／单工具包加两个较大的包（FreeBSD-runtime、FreeBSD-utilities）组成。",
    "这段的材料很具体：传统 base.txz 是一个 tarball，pkgbase 把它拆成许多包加两个大包。发行版过去以 tarball 为单位交付，包化后以包集合为单位交付；单位一变，发行版就不再是那个不可分的整体。",
    "第二段引文把方向指得更远：作者主张 FreeBSD 项目不仅托管 pkgbase 包集合，还应构建 FreeBSD 容器镜像，或托管镜像仓库、或发布到 docker.io 这类公共仓库。",
    "为什么容器镜像能说明发行版概念衰减？因为容器镜像不是发行介质，而是按需组装的软件集合：用户拉一个镜像，得到的是挑选过的包，而不是一套完整系统。发行版从交付物退为可选组合。",
    "thesis 说“系统改述为可管理的软件集合”，2023 年的材料给出两个层次：底层是 pkgbase 的包集合，上层是容器镜像的组合。两层都以集合为单位，而不是以版本为单位；版本仍在，但退为集合的一个属性。",
    "这也有反面：文章承认镜像里的包选择 fairly arbitrary，且不被项目签名或支持。集合化的自由与集合化的责任是同一件事的两面；发行版概念衰减，意味着“谁来担保这套集合”的问题被放大。",
    "与 15.8.2 及 15.8.3 的分工：15.8.2 记管理面的三层（包元数据、仓库、签名），15.8.3 记组织含义（职责转给包维护者）；本节记概念层的变化（发行版转集合），三节合看才是集合化的完整论述。",
    "与 15.1.x 的关系：15.1 记打包化的定义（base 变包集合），本节记这一定义的后果（发行版概念随之衰减）。前者是机制，后者是语义；同一件事的两个层面。",
    "限度：文章讲的是容器镜像这一使用场景，不代表 FreeBSD 官方放弃发行版；15.0 仍发布 RELEASE 与安装镜像。本节只按文章记“base.txz 被细分”“项目应构建容器镜像”两项主张，不把作者建议读成官方路线。",
    "小结：发行版概念的衰减，在 2023 年的文章里有两条线索：base.txz 被 pkgbase 拆成包集合，容器镜像按需组合包。两条都指向“系统作为可管理集合”的表述，而不是“一个发行版”。",
    "“发行版”在 FreeBSD 语境里原本有两层：一是发行件（RELEASE 镜像），二是发行线（stable 与 releng 分支）。包化先动第一层，把镜像拆成包；第二层暂时未动，分支仍在。概念衰减因此是渐进的，不是宣布废止。",
    "容器镜像的流行提供了外部压力：Linux 生态以镜像为交付单位，FreeBSD 若只有 ISO，接入云原生流程就要多做一步。文章主张项目自建镜像，正是对这种压力的回应。",
    "但镜像不是万能：文章自己说镜像里的包选择 fairly arbitrary，且不可复现、不被签名。集合化把“选什么”交给镜像作者，也把“信谁”的问题留给了用户；发行版概念衰减后，治理问题反而更尖。",
    "与 15.1.3 的衔接：15.1.3 记 15.0 的仓库与手册页正式化，本节记包化在概念层的后果。正式化给了集合一个官方入口，概念衰减则说明入口之外还有很长的语义变化。",
    "对研究者而言，发行版一词在 2023—2025 年的材料里开始分叉：官方仍说 RELEASE，开发者说 image 与 package set。两种说法并存，正是概念衰减的证据；本节不替任何一方统一用语。文章还把镜像与 distroless 项目相比，说明集合化的参照系已是容器生态，而不是传统发行版；这一比较本身就表明语汇在迁移，参照系已换成镜像大小与层数等指标。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）/"
files = {
    BASE + "15.2-基本系统首次拥有独立的软件包生命周期/15.2.3-独立生命周期的风险.md": (
        fm("15.2.3", "15.2", "独立生命周期带来版本漂移风险，风险由元数据校验吸收。",
           "2026-12-08 g6-b025 以 2023《FreeBSD Journal》容器镜像文（ref 1982，L3）填充")
        + "# 15.2.3 独立生命周期的风险\n\n" + "\n\n".join(P1523) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499661", "文章记：alpha.pkgbase.live 因失去资助停摆，一度无公开 pkgbase 仓库。") + "\n"
        + block(b4, "CL-RM-499662", "文章记：自建镜像即便用 FreeBSD 包仓库的包，也不被项目签名或支持。") + "\n"),
    BASE + "15.8-15.x：FreeBSD 从“发行版”走向“可管理的系统软件集合”/15.8.1-发行版概念的衰减.md": (
        fm("15.8.1", "15.8", "发行版概念随包化衰减，系统改述为可管理的软件集合。",
           "2026-12-08 g6-b025 以 2023《FreeBSD Journal》容器镜像文（ref 1982，L3）填充")
        + "# 15.8.1 发行版概念的衰减\n\n" + "\n\n".join(P1581) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499659", "文章记：pkgbase 把 base.txz 细分为单库／单工具包加 runtime／utilities 两个大包。") + "\n"
        + block(b2, "CL-RM-499660", "文章主张项目应构建 FreeBSD 容器镜像或托管／发布镜像仓库。") + "\n"),
}
for p, s in files.items():
    assert os.path.isdir(os.path.dirname(p)), p
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", p.split("/")[-1], len(s))
if c is not None:
    c.close()
r.close()