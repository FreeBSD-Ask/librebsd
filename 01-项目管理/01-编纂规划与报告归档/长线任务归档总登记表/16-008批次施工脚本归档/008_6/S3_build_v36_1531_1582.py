# -*- coding: utf-8 -*-
"""008-6 g6-b026 · V36 15.3.1 / 15.8.2 T318 填充（15.0 注记 + 2023 Journal 容器镜像文）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b026-008-6"
now = "2026-12-09 00:30:00"
SRC15 = ("FreeBSD Project. FreeBSD 15.0-RELEASE Release Notes[EB/OL]. 2025"
         "[2026-12-08]. https://www.freebsd.org/releases/15.0R/relnotes/.")
SRC23 = "RABSON D. FreeBSD container images[J]. FreeBSD Journal, 2023(Nov/Dec).[2026-12-08]."
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(ref, a, b, bi="0"):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id=? and block_index=?", [ref, bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return (f"<!-- DOC_MINE: ref{ref}#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b026）\n\n"
            f"{abstract}引文出处：{src}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 15\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("3917", "The FreeBSD installer, bsdinstall(8) , now supports", "base system installation is complete.")
b2, q2 = cut("3917", "For users of PRERELEASE, ALPHA, and BETA builds", "official release base system packages.")
b3, q3 = cut("1982", "This can be used when an image is pulled", "in the image repository.", "27")
b4, q4 = cut("1982", "The current mechanism for building images", "what was installed into the image.", "27")

EVS = [
    ("EV-SUP-005628", "SRC-ref:3917", b1, q1, "15.0 注记记：bsdinstall 现在支持在基本系统安装完成后下载并安装固件包（03c07bdc8b31）。", "2025-11-27", 0.95),
    ("EV-SUP-005629", "SRC-ref:3917", b2, q2, "15.0 注记记：PRERELEASE／ALPHA／BETA 用户不能直接用 pkg(8) 升级，须从源码树复制或强制安装 FreeBSD-pkg-bootstrap 引导包。", "2025-11-27", 0.95),
    ("EV-SUP-005630", "SRC-ref:1982", b3, q3, "2023 文章记：镜像拉取时可校验签名是否匹配；PGP＋签名库与 sigstore／cosign 两种路径并存。", "2023-11-01", 0.9),
    ("EV-SUP-005631", "SRC-ref:1982", b4, q4, "2023 文章记：镜像构建用 pkg 装 pkgbase 包进镜像层，好处是保留装入记录；pkg 元数据存 sqlite。", "2023-11-01", 0.9),
]
CLS = [
    ("CL-RM-499663", "FreeBSD 15.0 的 bsdinstall 支持在基本系统安装完成后下载并安装固件包（03c07bdc8b31）——安装入口开始以 pkg 取包。", "EV-SUP-005628"),
    ("CL-RM-499664", "15.0 注记记 pkgbase 升级不能直接用 pkg(8)，须先强制安装 FreeBSD-pkg-bootstrap 引导包或从源码树复制文件——升级入口以包模型重建。", "EV-SUP-005629"),
    ("CL-RM-499665", "2023 年文章记镜像签名的两条路径：PGP＋签名库（拉取时校验）与 sigstore／cosign（签名与镜像同存）——管理面的签名层以多种方案存在。", "EV-SUP-005630"),
    ("CL-RM-499666", "2023 年文章记镜像构建用 pkg 装 pkgbase 包进镜像层并保留装入记录，但 pkg 元数据存于 sqlite——管理面的元数据层可记录、难复现。", "EV-SUP-005631"),
]

for ev, src, bid, q, fact, edate, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, f"block:references_fulltext:{bid}", q, "en", fact, "quote", edate, "day", conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自官方注记或公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1531 = [
    "15.0 注记里有两条看似不相干的条目，放在一起却说明维护模型的统一：安装侧，bsdinstall 现在支持在基本系统安装完成后下载并安装固件包；升级侧，pkgbase 的升级要求先装 FreeBSD-pkg-bootstrap，再启用 FreeBSD-base 仓库。",
    "安装侧的引文很短：The FreeBSD installer, bsdinstall(8), now supports downloading and installing firmware packages after the FreeBSD base system installation is complete. 一句 now supports 说明安装器开始用 pkg 取包，而不只是装 base。",
    "升级侧的引文更长：对 15.0 的 PRERELEASE、ALPHA、BETA 用户，因 FreeBSD.org 基础设施的临期变更，不能直接用 pkg(8) 升级；打包式基本系统安装须从源码树复制文件，或从官方发行 base 包强制安装 FreeBSD-pkg-bootstrap。",
    "这段读起来像操作说明，但信息量在不能直接与须先引导：包化升级不是一步到位的更新，而是要先建立 pkg 与仓库的信任关系。升级因此被拆成引导、启用、更新三步。",
    "两条合看，安装与升级共用同一套 pkg 元数据：安装器装固件包，升级器装 base 包，二者都以包为操作单位。thesis 的三段统一因此可以落实为两个入口、一套元数据。",
    "维护这一段注记没有直接写；可推知的是：既然安装与升级都走 pkg，维护（补丁、更新）也走同一套仓库与签名。这一层须以 handbook 与 pkg 文档补证，本节只点到。",
    "统一模型也有代价：pkg 的引导包、仓库定义、密钥三者缺一不可；任何一环出错，升级就退回源码路径。注记把 Upgrading from Source 并列写在同一节，说明包化不是唯一路径。",
    "与 15.1.3 的分工：15.1.3 记仓库定义与密钥的正式化，本节记安装与升级两个入口怎么用这套仓库。前者是基础设施，后者是使用面；两节合看才是统一的全貌。",
    "15.0 的时间点也重要：注记把 pkgbase 升级写成 for users of PRERELEASE, ALPHA, and BETA builds——说明统一模型首先服务于预览用户，稳定版用户的路径还在过渡。这一限定不能略去。",
    "限度：注记是发行说明，不是操作手册；pkg-bootstrap 的具体命令、仓库启用后的更新命令，须回核 freebsd-base(7) 与 pkg 文档。本节只按注记记安装器取包、升级须引导两项事实。",
    "小结：安装、升级与维护改由包模型统一，在 15.0 注记里表现为两个入口：安装器装固件包，升级器先装 bootstrap 再启用仓库。两入口共用 pkg 元数据，这就是三段统一的注记依据。",
    "三步的顺序不是形式，而是信任链：先有 pkg（引导包），再有仓库（FreeBSD-base），最后才有更新。跳过任何一步，pkg 都不知道去哪里取 base 包。",
    "为什么 bootstrap 要用 force-install？因为它不是普通包，而是把 pkg 与仓库信任装进一个尚未包化的系统；force 的字样说明这一步绕过了正常的依赖检查。",
    "注记把 Upgrading from Source 并列在同一节，实际上给了两条路：包化升级与源码重建。两条路并存，说明 15.0 的统一是新增一条主路，不是拆掉旧路。",
    "从发行工程的角度看，pkg-bootstrap 是一个过渡件：等所有系统都包化后，它可能消失；但在 15.0，它是必备的引导。过渡件的存在，本身就是统一模型尚未完成的证据。",
    "安装侧固件包的意义也不只在固件：它证明 bsdinstall 已能调用 pkg、能访问仓库、能装包。安装器从写镜像变成装包，这是维护模型统一的起点。",
    "对用户而言，三段统一最直接的变化是升级命令的语义：过去是换发行件，现在是换包集合。命令可能仍叫 upgrade，但背后操作的单位变了。",
    "维护这一段还可以从补丁流程看：安全公告与勘误过去通过 freebsd-update 分发，包化后可由仓库直接更新相应包；分发路径变了，公告格式未变。这一层归 15.5 与 15.6，本节只点到。",
    "统一模型对第三方的影响也值得一提：打包基本系统后，第三方可以按包依赖声明需要哪个 base 包，而不必假设整套系统。依赖粒度变细，是统一模型的副产品。",
]

P1582 = [
    "软件集合不是把包堆在一起就完事；它需要管理面。2023 年那篇容器镜像文把管理面拆得很清楚：签名一层，pkg 元数据一层，仓库一层（仓库层见 15.2.3）。",
    "签名一层的引文：镜像可用 PGP 签名，并与签名库关联（本地目录或可信网站）；拉取镜像时校验签名是否匹配。另一种做法是 sigstore 的 cosign，把签名与镜像一起存放在镜像仓库。",
    "这段说明签名不是单一方案：PGP 加签名库、sigstore、cosign 三种路径并存。管理面的第一层因此不是有没有签名，而是签名与镜像怎么关联、由谁验证。",
    "元数据一层的引文：当前构建机制用 pkg 把 pkgbase 包装进镜像层；优点是方便，且保留装了什么 的记录；pkg 元数据存在 sqlite 数据库里。",
    "这段把记录当作管理的核心：包集合的可管理性，首先来自知道装了什么。pkg 元数据提供这份记录，但 sqlite 的形式带来可复现性问题——记录在，复现难。",
    "thesis 说三层构成管理面，2023 年的材料正好给出两层细节（签名、元数据），仓库层由 15.2.3 的 alpha.pkgbase.live 与标准仓库对照补上。三节交叉，才凑齐三层。",
    "三层之间的关系也值得说：仓库决定能装什么，元数据决定装了什么，签名决定敢不敢装。三者分别对应供给、记录、信任；缺任何一层，集合就不可管理。",
    "与 15.8.1 及 15.8.3 的分工：15.8.1 记概念衰减（发行版转集合），本节记管理面（三层），15.8.3 记组织含义（职责转给包维护者）。三节从语义、技术、组织三个角度写同一件事。",
    "限度：文章讲的是容器镜像的管理，不是 FreeBSD 官方 pkgbase 仓库的完整治理；官方仓库的签名与元数据规范须回核 pkg 文档。本节只按文章记签名路径与元数据记录两项事实。",
    "小结：软件集合的管理职责，由仓库、元数据、签名三层分担：仓库管供给，元数据管记录，签名管信任。2023 年的文章给出后两层的细节，仓库层由 15.2.3 补足；三层齐备，集合才可管理。",
    "仓库层虽然本节不引新证，但它的管理职责可以说清：仓库决定包的可见性与版本，镜像仓库决定镜像的可见性；两者都需有人运营、有人签名。",
    "签名层的复杂在于谁签：项目签、镜像作者签、第三方 sigstore 签，三种签名的信任含义不同。文章列三种路径，却没有给出统一信任模型，这正是管理面的未决处。",
    "元数据层的复杂在于记录什么：包名、版本、依赖、安装时间都可能进元数据；记录越多，复现越难。pkg 的 sqlite 把安装时间写进去，就是一个典型例子。",
    "三层之外还有一层常被忽略：文档。freebsd-base(7) 这类手册页告诉用户三层怎么用；没有文档，签名与元数据只是内部机制。15.1.3 已记手册页，本节只点到。",
    "从治理角度，三层的责任主体不同：仓库由 re 与 pkg 团队管，元数据由 pkg 工具生成，签名由安全官与镜像作者分担。管理职责因此是分片的，不是单一的。",
    "这也解释了为什么可管理的软件集合不是一句口号：它要求三层各有负责人、各有校验手段。缺一层，集合就退化为一堆包。",
    "文章作者是 1994 年起的 committer，这些观察带有内部人看外部化的意味：他既懂项目流程，又在做个人镜像；两种视角叠在一起，才看出管理面的缺口。",
    "签名与元数据的耦合也值得说：签名通常签的是镜像摘要，摘要由镜像内容算出；元数据若不可复现，摘要就不稳定，签名也随之失效。三层因此不是并列，而是串联。",
    "文章没有给出管理面的完整方案，但它把问题定位得很准：仓库、记录、信任三者缺一不可。后起的 15.0 正式化，正是按这三层补基础设施。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）/"
files = {
    BASE + "15.3-安装、升级与基本系统维护由新的模型重新统一/15.3.1-维护模型的三段统一.md": (
        fm("15.3.1", "15.3", "安装、升级与维护改由包模型统一，三段共用一套元数据。",
           "2026-12-08 g6-b026 以 FreeBSD 15.0-RELEASE 注记（ref 3917，L3）填充")
        + "# 15.3.1 维护模型的三段统一\n\n" + "\n\n".join(P1531) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block("3917", b1, "CL-RM-499663", "注记记：bsdinstall 支持安装后下载并安装固件包（03c07bdc8b31）。", SRC15) + "\n"
        + block("3917", b2, "CL-RM-499664", "注记记：pkgbase 升级须先装 FreeBSD-pkg-bootstrap 引导包。", SRC15) + "\n"),
    BASE + "15.8-15.x：FreeBSD 从“发行版”走向“可管理的系统软件集合”/15.8.2-软件集合的管理职责.md": (
        fm("15.8.2", "15.8", "管理面由包元数据、仓库与签名三层构成。",
           "2026-12-08 g6-b026 以 2023《FreeBSD Journal》容器镜像文（ref 1982，L3）填充")
        + "# 15.8.2 软件集合的管理职责\n\n" + "\n\n".join(P1582) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block("1982", b3, "CL-RM-499665", "文章记：签名可校验匹配，PGP／sigstore／cosign 路径并存。", SRC23) + "\n"
        + block("1982", b4, "CL-RM-499666", "文章记：镜像用 pkg 装包并保留记录，元数据存 sqlite。", SRC23) + "\n"),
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