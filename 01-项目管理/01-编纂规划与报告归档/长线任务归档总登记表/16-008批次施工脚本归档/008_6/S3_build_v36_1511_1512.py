# -*- coding: utf-8 -*-
"""008-6 g6-b023 · V36 15.1.1 / 15.1.2 T318 填充（2019 EuroBSDCon pkgbase 演讲，ref 694）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b023-008-6"
now = "2026-12-08 21:00:00"
SRC = ("VADOT E. pkgbase: are we there yet?[C/OL]//EuroBSDCon 2019. Lillehammer, Norway, "
       "2019-09-19[2026-12-08].")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(bi):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='694' and block_index=?", [bi]).fetchone()
    assert "\ufffd" not in t and "&#" not in t and "\u00ad" not in t
    return bid, t


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref694#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b023）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 15\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("16")
b2, q2 = cut("226")
b3, q3 = cut("196")
b4, q4 = cut("139")

EVS = [
    ("EV-SUP-005616", b1, q1, "2019 演讲记：pkgbase 用 pkg(8) 打包与更新 base；pkg 自 FreeBSD 10.0 起为默认包管理器；把 base 拆成多个包；2015 年由 bapt@ 启动。", 0.9),
    ("EV-SUP-005617", b2, q2, "2019 演讲记：pkgbase 尚未完全就绪但接近；bsd.*.mk 仍有缺陷；请人测试最小 pkgbase、逐包安装验证。", 0.9),
    ("EV-SUP-005618", b3, q3, "2019 演讲记：仓库层设元包；安装器装 FreeBSD-base／debug／lib32；更新时新包自动安装；同一包可有多候选（-noman／-nocapsicum）。", 0.9),
    ("EV-SUP-005619", b4, q4, "2019 演讲记：WITH／WITHOUT 仍控制构建内容，部分开关排除组件，部分改变二进制（如 KERBEROS／CAPSICUM）。", 0.9),
]
CLS = [
    ("CL-RM-499651", "2019 年 EuroBSDCon 演讲把 pkgbase 定义为：用 pkg(8) 打包与更新 base，pkg 自 FreeBSD 10.0 起为默认包管理器，base 拆成多个包，项目 2015 年由 bapt@ 启动。", "EV-SUP-005616"),
    ("CL-RM-499652", "同一演讲记 2019 年 pkgbase 状态为“尚未就绪但接近”：bsd.*.mk 仍有缺陷，作者请人测试最小 pkgbase 并逐包安装验证。", "EV-SUP-005617"),
    ("CL-RM-499653", "演讲记 pkgbase 以仓库层元包组织安装：安装器装 FreeBSD-base／debug／lib32，更新时新包自动安装，同一包可有多候选（-noman／-nocapsicum）——边界由包元数据表达。", "EV-SUP-005618"),
    ("CL-RM-499654", "演讲记 WITH／WITHOUT 仍控制构建内容：部分开关排除组件（APM／AMD），部分改变二进制（KERBEROS／CAPSICUM）——2019 年构建期开关与包元数据并存。", "EV-SUP-005619"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:694", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2019-09-19", "day", conf, now, now])
for cid, txt, ev in ([] if SKIP_S3 else CLS):
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开技术报告；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1511 = [
    "pkgbase 的定义，2019 年的演讲说得最直白：What is pkgbase? 用 pkg(8) 打包与更新基本系统；pkg(8) 自 FreeBSD 10.0 起就是默认包管理器；它把 base 拆成多个包；项目 2015 年由 bapt@ 启动。",
    "四个要点把打包化拆成四件事：工具（pkg）、起点（10.0 起的默认）、对象（base 拆包）、时间（2015 年启动）。四件合起来，才是 Packaged Base 的完整定义；只引“用 pkg 管 base”一句，会把工程史压成一句口号。",
    "“pkg(8) 自 10.0 起是默认包管理器”这一句很关键：它说明 pkgbase 不是另起一套包管理，而是让已经在用的 pkg 接管 base。工具不变、对象扩大——这是打包化能够推进的前提。",
    "2015 年这个起点也值得记：它比 15.0 正式化早了十年。十年间 pkgbase 从提案走到 15.0 的正式仓库，中间经历的是拆包、构建、镜像与安装器适配，而不是重新发明包管理。",
    "“把 base 拆成多个包”是定义的核心。基本系统此前是一个发行件加一份清单，之后是一组包加一份元数据；清单还在，但它描述的是包集合，而不是文件树。这一句为 15.1.2 的定义位移埋下伏笔。",
    "第二个引文给出 2019 年的进度：Are we there yet? 答案是 Not yet but close；还差 bsd.*.mk 里的一些缺陷；邀请人测试最小 pkgbase 并逐个安装包；联系 pkgbase@freebsd.org。",
    "“Not yet but close”是 2019 年的状态，不是 15.0 的状态。引用它，是为了说明打包化是一个有中间态的长期工程：2019 年已接近、但未完成，15.0 才把仓库与安装器补齐。",
    "“bsd.*.mk 里还有缺陷”这一句把工程难点指得很具体：打包化不是写一个 pkg 命令，而是改构建系统，让每个文件知道自己的包归属。缺陷留在 make 层，说明改动面在构建基础设施。",
    "“测试最小 pkgbase 并逐个安装包”是验收方法：不是装一整套，而是一包一包装，看是否每包都能独立工作。这个方法决定了拆包的粒度——包要能单独安装，才谈得上包集合。",
    "与 15.1.3 的分工：15.1.3 记 15.0 的仓库定义、密钥与手册页（正式化），本节记 2015—2019 的打包化本身（定义与进度）。两节一前一后，合起来才是 pkgbase 的完整时间线。",
    "限度：演讲是 2019 年的技术报告，不是官方政策文件；拆包清单、构建目标、安装器支持在 2019—2025 间多次变化，须回核各年源码与发布注记。本节只按演讲记“定义、起点、进度”三项，不把它当成 15.0 的最终设计。",
    "小结：基本系统的打包化，在 2019 年的演讲里有四条：用 pkg、10.0 起的默认、拆成多包、2015 年启动。四条规定了包集合的定义方式，也解释了为什么 15.0 的正式化能建立在既有工具上。",
    "演讲的标题本身也是材料：Are we there yet? 用问句做标题，说明 2019 年连作者都不认为打包化已经完成。标题与内容里的 Not yet but close 互相印证。",
    "为什么一项打包工程要十年？因为 base 不是普通软件：它有内核、启动器、库、rc、工具链，彼此版本必须一致。拆包后每个包都要与其余包协同，构建与升级的验证成本远高于应用包。",
    "pkg 接管 base 还有一个制度前提：pkg 的仓库与签名体系要能承载 base。应用包的仓库坏了只影响软件，base 的仓库坏了系统无法启动；因此 pkgbase 的签名与镜像必须比应用仓库更严。",
    "演讲把 Started in 2015 写进定义页，而不是历史页，说明作者把起点当作定义的一部分：pkgbase 不是 15.0 的新功能，而是一项有明确起始年份的长期项目。",
    "对读者而言，这四条也提供了一个判别标准：看到“把 base 拆成包”的说法，先问工具是不是 pkg、起点是不是 10.0、拆包是否按元数据；三条对上，才是 pkgbase，而不是别的打包方案。这也正好解释了为什么 15.0 的注记要先给仓库定义、密钥与手册页：没有这三样，包集合只是构建产物，不是可交付的定义面。",
]

P1512 = [
    "打包化改变的不只是安装方式，还有“基本系统”由什么定义。2019 年演讲里有一页讲 pkg groups：仓库层面的元包；安装器装 FreeBSD-base、FreeBSD-debug、FreeBSD-lib32 等；更新时新包自动安装；同一个包可有多个候选（-noman、-nocapsicum）。",
    "这段把定义权指向了包元数据：装哪些、装多少、装哪个变体，由元包与包名决定，而不是由一份文件清单决定。基本系统的边界因此变成包集合的边界，可以按元包组合伸缩。",
    "元包是关键机制：它本身不含文件，只声明依赖。安装器装 FreeBSD-base，实际装的是它拉进来的一组包；要裁剪，就换元包或加候选包。定义权从文件树转到依赖图。",
    "“更新时新包自动安装”这一句说明边界是动态的：版本升级可能引入新包，元包会把它带进来；用户不必改清单，包元数据替他决定。这是打包化与此前时代最大的差别之一。",
    "多个候选（-noman、-nocapsicum）则说明同一功能可以有不同包形态：不装 man、不开 Capsicum 的变体，由包名区分。边界不仅在“装不装”，还在“装哪个版本”，定义粒度更细。",
    "第二段引文给出另一面：WITH/WITHOUT 仍控制构建内容；有些开关只是把某个组件排除（WITHOUT APM、WITHOUT AMD），有些会改变二进制（WITHOUT KERBEROS、WITHOUT CAPSICUM）。",
    "把两段并读，2019 年的状态是“两种定义权并存”：构建期由 src.conf 的 WITH/WITHOUT 决定编什么，安装期由包元数据决定装什么。打包化没有取消前者，而是把后者加到前台。",
    "thesis 说“定义权转向包元数据”，准确说是“部分转向”：WITH/WITHOUT 仍在，且演讲后页承认尚无真正的解法（原文含连字，本批不引）。本节只按所引两段记“并存”，不把转向写成完成。",
    "这种并存也解释了打包化为何推进缓慢：只要构建期开关还在，包集合就无法完全表达所有组合；要让包元数据成为唯一定义面，须先把构建期开关收敛为包变体。2019 年时这一步尚未完成。",
    "与 15.1.1 的分工：15.1.1 记打包化是什么（工具、起点、拆包），本节记打包化把定义权挪到哪里（元包、候选、自动安装与构建开关）。两节共用同一份演讲，取页不同。",
    "限度：演讲不给元包的完整清单，也不给候选包的命名规则；这些须回核 release/packages 下的 ucl 与 pkg 仓库元数据。本节只按演讲记“元包机制”与“构建开关并存”两项事实。",
    "小结：打包化后的基本系统边界，随元包与候选包变动；定义权从文件清单转向包元数据，但 2019 年仍与 WITH/WITHOUT 并存。这一“部分转向”正是 thesis 所说“定义位移”的实态。",
    "元包机制还有一个副作用：包名成为公共接口。FreeBSD-base 这样的名字一旦写进安装器与文档，就不能随意改；改名等于改契约。定义权转向元数据，也意味着命名权变成治理对象。",
    "候选包（-noman、-nocapsicum）说明打包化把“编译选项”变成了“包选择”。过去在 src.conf 里关 man，现在可以装不带 man 的包；同一目标，两种路径，定义面因此重叠。",
    "演讲后页承认 WITH/WITHOUT 与包变体之间“没有真正的解法”，这句话比任何结论都重要：它说明 2019 年的定义位移是未完成的，包元数据还没有完全接管构建开关。",
    "从治理角度看，定义权分散在两个层面会带来责任问题：构建期开关由 src 维护者管，包元数据由 pkgbase 与 re 管；一个组件该不该在 base 里，可能两边都能决定，也可能两边都不决定。",
    "15.0 的正式化并没有消灭这种并存：src.conf 仍在，包集合也仍在。差别在于默认路径变了——安装器按元包装，构建开关退为定制手段。这一层归 15.2 与 15.3，本节只点到为止。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）/"
files = {
    BASE + "15.1-Packaged Base 改变 FreeBSD 的基本系统定义/15.1.1-基本系统的打包化.md": (
        fm("15.1.1", "15.1", "Packaged Base 把基本系统纳入包管理，定义由清单转为包集合。",
           "2026-12-08 g6-b023 以 2019 EuroBSDCon pkgbase 演讲（ref 694，L3）填充")
        + "# 15.1.1 基本系统的打包化\n\n" + "\n\n".join(P1511) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499651", "2019 演讲记：pkgbase 用 pkg(8) 打包与更新 base、拆成多包、2015 年由 bapt@ 启动。") + "\n"
        + block(b2, "CL-RM-499652", "2019 演讲记：pkgbase 尚未就绪但接近，bsd.*.mk 仍有缺陷。") + "\n"),
    BASE + "15.1-Packaged Base 改变 FreeBSD 的基本系统定义/15.1.2-打包化的定义位移.md": (
        fm("15.1.2", "15.1", "打包化后基本系统的边界随包清单变动，定义权转向包元数据。",
           "2026-12-08 g6-b023 以 2019 EuroBSDCon pkgbase 演讲（ref 694，L3）填充")
        + "# 15.1.2 打包化的定义位移\n\n" + "\n\n".join(P1512) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499653", "演讲记：仓库层元包组织安装，更新时新包自动安装，多候选由包名区分。") + "\n"
        + block(b4, "CL-RM-499654", "演讲记：WITH／WITHOUT 仍控制构建内容，与包元数据并存。") + "\n"),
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
