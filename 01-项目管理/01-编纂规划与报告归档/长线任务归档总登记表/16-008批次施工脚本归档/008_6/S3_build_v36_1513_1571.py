# -*- coding: utf-8 -*-
"""008-6 g6-b018 · V36 15.1.3 / 15.7.1 T318 填充（15.0 注记＋13.0 注记）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b018-008-6"
now = "2026-12-08 15:00:00"
SRC15 = ("FreeBSD Project. FreeBSD 15.0-RELEASE Release Notes[EB/OL]. 2025"
         "[2026-12-08]. https://www.freebsd.org/releases/15.0R/relnotes/.")
SRC13 = ("FreeBSD Project. FreeBSD 13.0-RELEASE Release Notes[EB/OL]. 2021"
         "[2026-12-08]. https://www.freebsd.org/releases/13.0R/relnotes/.")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(ref, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id=?", [ref]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "&#" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return (f"<!-- DOC_MINE: ref{ref}#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b018）\n\n"
            f"{abstract}引文出处：{src}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 15\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut(3917, "The FreeBSD-base repository is now defined", "enabled: yes } .")
b2, q2 = cut(3917, "FreeBSD-EN-23:19:pkgbase", "FreeBSD 14.0-RELEASE.")
b3, q3 = cut(3917, "A new freebsd-base(7) manual", "update a system with them.")
b4, q4 = cut(3917, "The venerable 32-bit hardware platforms", "We thank them for their service.")
b5, q5 = cut(3912, "Removed support for version 5 of the 32-bit ARM architecture", "TARGET_ARCH of armv7 .")

EVS = [
    ("EV-SUP-005597", "SRC-ref:3917", b1, q1, "15.0 注记记：FreeBSD-base 仓库已定义在 /etc/pkg/FreeBSD.conf，默认禁用；旧 pkgbase 安装须删旧定义并改为一行启用（5d832135a971）。", "2025-11-27", 0.95),
    ("EV-SUP-005598", "SRC-ref:3917", b2, q2, "15.0 注记勘误清单载 FreeBSD-EN-23:19:pkgbase（2023-12-05）：14.0-RELEASE 的 pkgbase 版本号有误。", "2023-12-05", 0.95),
    ("EV-SUP-005599", "SRC-ref:3917", b3, q3, "15.0 注记记：新增 freebsd-base(7) 手册页，说明基本系统包布局与更新方法（e1632b827b1a）。", "2025-11-27", 0.95),
    ("EV-SUP-005600", "SRC-ref:3917", b4, q4, "15.0 注记记：i386、armv6、32 位 powerpc 退役；32 位应用由 64 位平台兼容模式承接；armv7 为最后受支持的 32 位平台。", "2025-11-27", 0.95),
    ("EV-SUP-005601", "SRC-ref:3912", b5, q5, "13.0 注记记：移除 32 位 ARMv5 支持，TARGET=arm 默认改为 armv7（eb4977bd0fb2）。", "2021-04-13", 0.95),
]
CLS = [
    ("CL-RM-499632", "FreeBSD 15.0 把 FreeBSD-base 仓库定义写入 /etc/pkg/FreeBSD.conf 但默认禁用；此前装过 pkgbase 的系统须删旧定义并改为一行启用（5d832135a971）——pkgbase 由预览配置转为系统内置定义。", "EV-SUP-005597"),
    ("CL-RM-499633", "15.0 注记的勘误清单载 FreeBSD-EN-23:19:pkgbase：2023-12-05 修正 14.0-RELEASE 的 pkgbase 版本号——pkgbase 在 14.x 已入发行视野。", "EV-SUP-005598"),
    ("CL-RM-499634", "15.0 新增 freebsd-base(7) 手册页，说明基本系统包的布局与更新方法（e1632b827b1a）——pkgbase 正式化伴随文档补齐。", "EV-SUP-005599"),
    ("CL-RM-499635", "15.0 退役 i386、armv6 与 32 位 powerpc，32 位应用改由 64 位平台兼容模式承接，armv7 为最后受支持的 32 位平台——32 位平台名单以官方注记在案。", "EV-SUP-005600"),
    ("CL-RM-499636", "FreeBSD 13.0 移除 32 位 ARMv5 支持，TARGET=arm 默认改为 armv7（eb4977bd0fb2）——32 位退役先自更老的指令集开始。", "EV-SUP-005601"),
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
              [cid, txt, "FACT", "L3", "引文逐字自官方发行注记；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P1513 = [
    "pkgbase 不是 15.0 一夜之间出现的。15.0 注记的勘误清单里保留着一条 FreeBSD-EN-23:19:pkgbase（2023-12-05），题指 14.0-RELEASE 的 pkgbase 版本号有误。这条勘误证明 14.0 时 pkgbase 已进入发行视野，只是版本号还没算对；预览与正式之间的界线，正可以从这类痕迹看出来。",
    "正式化的第一个标志是仓库定义。注记记：FreeBSD-base 仓库现在定义在 /etc/pkg/FreeBSD.conf 中，默认禁用；凡在 15.0-RC1 之前（releng/15.0）或 11 月 15 日之前（stable 与 main 快照）装过 pkgbase 的系统，须从 /usr/local/etc/pkg/repos/ 删掉旧定义，改为一行 FreeBSD-base: { enabled: yes }。",
    "这段信息量很大：仓库从“用户自己加”变成“系统自带但默认关闭”；旧配置须让位给新定义；启用方式收敛为一行。三项合起来，就是预览到正式的过渡机制——不是一刀切，而是把旧配置迁移写成可执行步骤。",
    "为什么默认禁用？注记没有解释；可确认的是事实：定义在，开关关。默认关闭意味着升级路径不会被自动改写，用户须显式启用。这与 15.0 把 pkgbase 定位为“正式可用但非默认”的姿态一致；注记不喊口号，只用开关状态表态。",
    "第二个标志是文档。注记在 Manual Pages 下记：新增 freebsd-base(7) 手册页，讲基本系统包的布局，以及如何用这些包更新系统。能力进基本系统，手册页同步进——这与 10.1 换 clang、10.3 换 pkg 的做法一脉相承，说明项目把“可查”当作正式化的一部分。",
    "第三个标志是密钥与配置样例的下发方式。thesis 说“配置样例由源码树提供”，注记的升级说明正是如此：从 head、stable/15 或 releng/15.0 的源码树复制 FreeBSD.conf.quarterly-release 与 pkgbase-15 密钥；没有新源码的用户，则用“较不安全但更简单”的办法，安装后校验 checksum。",
    "“较不安全但更简单”这句限定值得记下。它说明过渡期存在两条信任路径：源码树提供的密钥是推荐路径，安装后校验是退路。两条并存，正是“密钥与仓库并行”的具体形态；注记不掩饰退路的安全代价，也不把它说成等价方案。",
    "时间界标写得很细：releng/15.0 用 15.0-RC1，stable 与 main 用 11 月 15 日。两个界标并列，说明不同分支的预览窗口不同；把日期写进注记，等于给迁移设了可核对的时点，而不是笼统说“升级后请调整”。",
    "与 15.1.1 及 15.1.2 的分工：15.1.1 记打包化本身，15.1.2 记定义位移，本节记预览到正式的过渡机制——仓库定义、密钥、配置样例与手册页四项。三节共用同一批注记，取句不同，不互相替代。",
    "勘误的存在还有一层意义：预览期不是“无记录阶段”。pkgbase 在 14.0 就出过版本号错误，且有 EN 编号；这类记录比发布公告更能说明当时的状态，因为它记的是出错与修正，而不是愿景。",
    "限度：注记不给 pkgbase 在 14.x 的启用率，也不给 15.0 默认仓库的签名细节；这些须回核 freebsd-base(7) 与 pkg 仓库文档。本节只按注记记“定义、禁用、迁移、手册页”四项事实，不作采用度的推断。",
    "小结：预览到正式的过渡，以“仓库定义进系统、默认关闭、旧配置迁移、手册页补齐”四项为标志；密钥与配置样例由源码树提供，与仓库并行。这就是 thesis 所说的过渡形态在注记层面的具体样子。",
    "迁移步骤还暴露一个事实：pkgbase 配置此前分散在 /usr/local/etc/pkg/repos/，属用户自管；15.0 把它收进 /etc/pkg/FreeBSD.conf，属系统自管。位置从 local 移到 etc，正是“预览到正式”在文件系统上的投影，比任何宣言都具体。",
    "仓库默认关闭还有一个操作后果：全新安装与升级安装的 pkgbase 状态不同——前者须手动启用，后者须迁移旧定义。注记把两种情况分开写，说明过渡不是单一动作，而是按安装来源分流的。",
]

P1571 = [
    "15.0 的架构段只有一段话，却是一份名单：i386、armv6 与 32 位 powerpc 三个“venerable 32-bit hardware platforms”已退役；32 位应用支持改由各 64 位平台的兼容模式承担；armv7 留作最后一个受支持的 32 位平台；末尾一句“We thank them for their service”。",
    "名单的写法值得注意：平台按“硬件平台”列，不按“架构”列。i386 是架构名也是平台名，armv6 与 32 位 powerpc 同理；三种平台并列，说明退役决定按平台整体做出，不是按某个 CPU 型号逐个裁掉。",
    "兼容模式的安排是名单的另一半：32 位应用不死，改在 64 位平台里跑。这一句把“退役”与“断供”区分开——退役的是 32 位硬件平台，不是 32 位应用能力；读者若把两者混为一谈，就会误判 15.0 之后 32 位软件的处境。",
    "armv7 的例外写得明确：它是“last supported 32-bit platform”。一个 last 把时间维度写进来——不是“暂不退役”，而是“最后一块”；后续若再退，32 位平台就清零。这个措辞比“继续支持”更重，也更可核对。",
    "“We thank them for their service”是发行注记里少见的抒情句。正式文档写这句话，等于承认平台退役有情感成本；研究者可以把它当作项目文化的材料，但不应据此推断退役决策的情感因素——注记只留下这句话，没有留下理由。",
    "名单不是 15.0 一夜之间形成的。13.0 注记已记：Removed support for version 5 of the 32-bit ARM architecture. Building for TARGET=arm now defaults to a TARGET_ARCH of armv7.——ARMv5 在 13.x 先退，armv7 成为 ARM 32 位的默认目标。两步之间隔了两个大版本。",
    "把两步并读，可见退役是分层推进的：先退更老的指令集（ARMv5），再退整个 32 位平台族（i386、armv6、32 位 powerpc），最后只留 armv7。名单因此不是静态清单，而是一条时间线的终点；只读 15.0 一段，会看不到前面的铺垫。",
    "为什么留 armv7？注记不给理由。可确认的是它在 13.0 时已是 TARGET=arm 的默认架构，生态与工具链的惯性可能是一个因素；但注记未写，本节不代推测。这里只记“留了”，不解释“为何留”。",
    "名单的时间维度还有一层：13.0 到 15.0 之间隔了 14.x。也就是说，ARMv5 退役之后，项目用了一个完整大版本观察 32 位 ARM 的收敛情况，才在 15.0 做整体退役。这个节奏说明名单不是仓促决定，而是按版本逐步收紧。",
    "与 13.4 及 13.6 的分工：13.4 记“传统 32 位世界与主体系统开始明显分离”，13.6 记“历史架构进入最后支持阶段”，本节记 15.0 的退役名单与 armv7 例外。三处合起来，才是 32 位退出的完整过程；本节只负责终点。",
    "限度：注记只列名单与兼容模式，未给各平台的最后构建日期，也未给 32 位兼容模式的覆盖范围；这些须回核各分支的提交记录与 handbook。本节不作“何时彻底消失”的推断，也不把 armv7 的保留读成永久承诺。",
    "小结：15.0 的名单把 32 位退役推到终点站——i386、armv6、32 位 powerpc 退，armv7 留；32 位应用由兼容模式承接。一句话四个分句，正好是一份可核对的退役清单，也是 thesis“除 armv7 外全部移除”的原文依据。",
    "venerable（可敬的）这个形容词也是材料：注记不用 legacy 或 obsolete，而用带敬意的词，并把 i386、armv6 与 32 位 powerpc 并列。措辞选择说明项目把这些平台当作历史贡献者，而不是包袱；这与末尾致谢句相互呼应。",
    "兼容模式还有一层未写明的边界：注记没说它覆盖到什么程度，也没说会保留多久；可确认的只是它存在，且由各 64 位平台各自提供。读者若把它当作永久承诺，就超出了注记的记载范围。",
    "名单的三者并列还有一处不对称：i386 与 armv6 分属 x86 与 ARM 两条线，32 位 powerpc 属另一条完全不同的指令集线；三条线同时退役，说明判据不是指令集同源，而是“32 位”这一共同属性。项目按位宽收口，而不是按家族收口。",
    "13.0 把 TARGET=arm 的默认目标改为 armv7，实际上已把 armv6 降为须显式指定的对象；15.0 的退役只是把这个默认变化推到终点。回看两步，armv6 的退场从默认值改变时就已开始。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）/"
files = {
    BASE + "15.1-Packaged Base 改变 FreeBSD 的基本系统定义/15.1.3-预览到正式的过渡.md": (
        fm("15.1.3", "15.1", "配置样例由源码树提供，过渡期以 pkgbase 密钥与仓库并行。",
           "2026-12-08 g6-b018 以 FreeBSD 15.0-RELEASE 官方发行注记（ref 3917，L3）填充")
        + "# 15.1.3 预览到正式的过渡\n\n" + "\n\n".join(P1513) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n" + qlines(q3) + "\n\n"
        + block(3917, b1, "CL-RM-499632", "注记记：FreeBSD-base 仓库进 /etc/pkg/FreeBSD.conf 但默认禁用，旧 pkgbase 配置须迁移（5d832135a971）。", SRC15) + "\n"
        + block(3917, b2, "CL-RM-499633", "注记勘误清单载 EN-23:19:pkgbase：14.0-RELEASE 的 pkgbase 版本号有误。", SRC15) + "\n"
        + block(3917, b3, "CL-RM-499634", "注记记：新增 freebsd-base(7) 手册页，说明基本系统包布局与更新。", SRC15) + "\n"),
    BASE + "15.7-传统 32 位系统退出主体平台体系/15.7.1-32 位退出的名单.md": (
        fm("15.7.1", "15.7", "15.0 移除除 armv7 外的全部 32 位指令集架构支持。",
           "2026-12-08 g6-b018 以 FreeBSD 15.0／13.0 官方发行注记（ref 3917／3912，L3）填充")
        + "# 15.7.1 32 位退出的名单\n\n" + "\n\n".join(P1571) + "\n\n"
        + qlines(q4) + "\n\n" + qlines(q5) + "\n\n"
        + block(3917, b4, "CL-RM-499635", "注记记：i386／armv6／32 位 powerpc 退役，armv7 为最后 32 位平台。", SRC15) + "\n"
        + block(3912, b5, "CL-RM-499636", "13.0 注记记：移除 ARMv5，TARGET=arm 默认改 armv7（eb4977bd0fb2）。", SRC13) + "\n"),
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
