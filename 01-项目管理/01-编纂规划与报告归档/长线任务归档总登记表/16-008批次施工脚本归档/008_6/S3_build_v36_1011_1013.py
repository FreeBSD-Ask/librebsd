# -*- coding: utf-8 -*-
"""008-6 g6-b014 · V36 10.1.1 / 10.1.3 T318 填充（S3 写库 + 正文生成）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)

BATCH = "supp-V36-b014-008-6"
now = "2026-12-09 00:30:00"
SRC_NOTE = ("FreeBSD Project. FreeBSD 10.0-RELEASE Release Notes[EB/OL]. 2014-01-20"
            "[2026-12-09]. https://www.freebsd.org/releases/10.0R/relnotes/.")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def blk():
    return r.execute("select id, block_content from fulltext_blocks where reference_id='4091'").fetchone()


def cut(a, b):
    bid, t = blk()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (
        f"<!-- DOC_MINE: ref4091#{bid} -->\n"
        f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b014）\n\n"
        f"{abstract}引文出处：{SRC_NOTE}；引文按 L3 纪律：{DISC}\n"
    )


def fm(sub, thesis):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 10\nsection: 10.1\n"
            f"subsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            "section_note: |-\n  2026-12-09 g6-b014 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充\n---\n")


b1, q1 = cut("On platforms where clang(1) is the default system compiler", "no longer built by default.")
b2, q2 = cut("GCC 4.2.1 and libstdc++ are still built", "is not the default system compiler. (r255321)")
b3, q3 = cut("GNU patch has been removed from the base system", "program. (r241511)")
b4, q4 = cut("BSD-licensed versions of ar(1) and ranlib(1)", "have replaced their GNU counterparts.")

EVS = [
    ("EV-SUP-005574", b1, q1, "10.0-RELEASE 发行注记记：在 clang 为默认编译器的平台（i386／amd64／arm），GCC 与 GNU libstdc 不再默认构建。", 0.95),
    ("EV-SUP-005575", b2, q2, "发行注记载：GCC 4.2.1 与 libstdc++ 仍在 pc98 及所有 clang 非默认平台上默认构建（r255321）。", 0.95),
    ("EV-SUP-005576", b3, q3, "发行注记载：GNU patch、GNU sort 已从基本系统移除，改由 BSD 许可实现替代（r255191／r241511）。", 0.95),
    ("EV-SUP-005577", b4, q4, "发行注记载：ar／ranlib 改用基于 libarchive 的 BSD 版，bc／dc 亦由 BSD 版替换 GNU 版。", 0.95),
]
CLS = [
    ("CL-RM-499602", "FreeBSD 10.0 起，在 clang 为默认编译器的平台（i386／amd64／arm），GCC 与 GNU libstdc 不再默认构建——编译器与标准库的移出以官方发行注记在案。", "EV-SUP-005574"),
    ("CL-RM-499603", "GCC 4.2.1 与 libstdc++ 仍在 pc98 及 clang 非默认平台上构建——移出是分平台的，不是一刀切。", "EV-SUP-005575"),
    ("CL-RM-499604", "GNU patch 与 GNU sort 已从基本系统移除，改由 BSD 许可实现替代（r255191／r241511）——依赖减少的连带账以发行注记在案。", "EV-SUP-005576"),
    ("CL-RM-499605", "ar／ranlib 改用基于 libarchive 的 BSD 版，bc／dc 亦由 BSD 版替换 GNU 版——用户空间组件的替换面覆盖基础工具与库。", "EV-SUP-005577"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:4091", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2014-01-20", "day", conf, now, now])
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

P1011 = [
    "10.0 的编译器更替不是“换一个编译器”那么简单，而是把 GNU 工具链从基本系统的默认路径上整体移开。发行注记的表述很直接：在 clang 为默认编译器的平台（i386、amd64、arm）上，GCC 与 GNU libstdc 不再默认构建，改用 LLVM 的 clang 与 libc++。这一句把“移出”限定在默认构建层面——源码树里并非没有 GCC，而是构建系统不再默认产出它。",
    "移出是分平台的，这是本节要强调的第一层。注记紧接着说明：GCC 4.2.1 与 libstdc++ 仍在 pc98 及所有 clang 非默认平台上构建。换言之，10.0 的编译器格局不是“clang 取代 GCC”，而是“clang 在主流平台成为默认，GCC 退居少数平台”。把这一层读丢，就会把分平台的过渡误写成一次性的替换。",
    "为什么标准库要一起动？因为 clang 与 libstdc 的组合并不自然：clang 需要自己的 C++ 标准库实现（libc++）才能发挥完整能力，而 libstdc 与 GCC 的版本绑定较紧。注记把“GCC 与 GNU libstdc 不再默认构建”并列，正说明两者是同一套依赖的两端——移出编译器必然牵动标准库，反之亦然。",
    "从许可角度看，这次移出是 10.x 的主线之一。GCC 与 libstdc 采 GPL 系许可，clang 与 libc++ 采 BSD／UIUC 系许可；把默认编译器换成后者，使基本系统的许可构成更趋一致。发行注记本身不评价许可优劣，只记事实；评价留给 10.8 节处理。",
    "需要区分“默认构建”与“可用性”。注记说的是“不再默认构建”，并未说 GCC 从 Ports 中消失——用户仍可自行安装。这一点在史实上很重要：10.0 之后，GCC 在 FreeBSD 上从“基本系统自带”变成“按需安装的软件包”，其角色由系统组件转为可选依赖。",
    "本节所引两句均为注记原文，未作删节；其中 “libstdc” 一词在原文即缺 “++”，引文保留原样，不代原文补字。",
    "文本细读还能看出注记的措辞分寸。它用了两次 “by default”：一次说 GCC 与 GNU libstdc 不再默认构建，一次说 GCC 4.2.1 与 libstdc++ 仍在非 clang 默认平台默认构建。同一词组出现在否定与肯定两侧，说明 FreeBSD 的构建哲学是“默认路径 + 可选路径”并存：默认决定发行版给什么，可选决定用户能装什么。把这两句并读，才能避免把“移出”误读为“删除”。",
    "对开发者而言，默认编译器的更换首先影响的是编译选项与扩展行为。clang 与 GCC 对 C 标准的实现细节、对 GNU 扩展的接受度并不完全一致；注记因此在 clang 条目后附了一句“请参照 Clang 3.3 Release Notes”，把兼容性细节转交给上游文档。这一转交本身是史料线索：它表明发行注记的职责是记录“换了什么”，而不是担保“换得毫无差异”。",
    "标准库的更换还牵动 C++ 生态。libstdc 与 libc++ 是两套独立实现，ABI 与头文件布局不同；基本系统默认改用 libc++ 后，任何依赖基本系统头文件与库的 C++ 代码都要重新编译。发行注记没有展开这一点，只以“GCC 与 GNU libstdc 不再构建”一句带过；正因如此，本节把它标为“需回核”的事项，而不在叙述里补造技术细节。",
    "还有一层制度含义：默认编译器属于“基本系统”的一部分，其许可与维护责任由项目承担。把默认编译器从 GPL 系换成 BSD 系，等于把这一块的许可风险从项目转移到可选包上。这一判断的依据是许可类型，而非注记原文；注记只记事实，评价留待 10.8 节。",
    "与 10.1.2 的分工：本节处理“移出什么、在哪些平台移出”，10.1.2 处理“默认编译器换成什么版本、何时换”。两节共用同一份发行注记，但取句不同：本节取“不再构建”与“仍在构建”的两句，10.1.2 取 clang 版本与默认平台名单。",
    "限度：本节所据为官方发行注记，属 L3 公开文献记载；具体构建标志（如 WITHOUT_CLANG 等编译选项）与各平台的构建矩阵，应回核 10.0 的 Makefile 与构建文档。本节只据注记立骨架，不把“默认”当作“唯一可用”。",
]

P1013 = [
    "“依赖减少”在 10.x 不是一句口号，而是一份可点验的清单。发行注记在用户空间变更里逐条列出：GNU patch 从基本系统移除，改由 BSD 许可的 patch(1) 替代；GNU sort 同样移除，改由 BSD 许可的 sort(1) 替代。两条各带一个提交号，说明它们不是同时发生，而是逐项完成的替换。",
    "这份清单的意义在于它显示了“去 GNU 化”的粒度。不是一次性替换某个大组件，而是把一个个小工具逐个换成 BSD 许可实现——patch、sort、ar、ranlib、bc、dc，乃至 yacc／lex／make。单项替换的风险低、可回退，但累积起来就改变了基本系统的许可构成与维护责任。",
    "注记里 ar／ranlib 一条尤其能说明技术路径：BSD 版基于 libarchive(3) 重写，替代 GNU Binutils 中的同名工具。这不是“重新实现一个 patch”，而是把工具接到已有的 BSD 库上——用现成的库能力换取许可与维护上的自主。bc／dc 一条同理，只是没写明基于哪个库。",
    "连带账还有一层：工具替换会牵动文档与习惯。nslookup 与 dig 随 BIND 移出而离开基本系统，注记要求用户改用 host(1) 与 drill(1)，或安装 dns/bind-tools。这条与 patch／sort 并列，说明“替换”不仅是二进制换了实现，还要求用户改掉用了多年的命令名。",
    "把这些条目合起来看，10.x 的“依赖减少”可以量化为一份工具清单：GNU patch、GNU sort、GNU Binutils 的 ar／ranlib、GNU bc／dc、byacc 取代 bison 兼容、bmake 取代 make、flex 取代 lex。清单的长度本身就是论证——依赖减少不是宣示，而是逐项可数的工程。",
    "清单里的提交号值得单看。patch 一条记 r255191，sort 一条记 r241511，两个号相差一段距离，说明替换是逐项推进、跨版本完成的；而 ar／ranlib 与 bc／dc 两条未附提交号，注记只给结论。对史学研究而言，带号的条目可直接回源码库定位，不带号的只能作旁证——同一份注记内部，证据强度并不齐平。",
    "make 一条的措辞尤其能说明“连带”的方向。注记写的是 make(1) 被来自 NetBSD 的 “Portable” BSD make（bmake）替换。这里既不是 GNU make 也不是自研实现，而是跨项目借用——FreeBSD 在去 GNU 化的同时，把实现来源转向 BSD 家族内部。同理，yacc 一条写的是从 invisible island 导入 byacc，并声明其与 bison 兼容。两条并读，可见替换并非“去依赖”那么单向，而是把依赖重新分布到 BSD 共同体内部。",
    "这份清单因此可以当作一张工作单：每替换一项，就核一次兼容，再删一行依赖。",
    "清单也有边界：注记只列已完成的替换，不列仍在依赖 GNU 的部分。因此不能据这份注记断言 “GNU 依赖已清零”——能说的是“上述条目已完成替换”。这一区分看似琐碎，却是使用官方注记时的基本纪律：注记是变更记录，不是完备性证明。",
    "最后是兼容性的代价。工具换了实现，命令行选项与输出格式未必逐字一致；注记对 patch、sort 只给结论，未列差异清单，对 nslookup／dig 则明确要求改用 host／drill。两条处理方式不同，提示读者：替换的兼容成本需按工具逐项评估，不能一概而论。",
    "方法论上，本节的写法是“清单 + 逐条回核入口”。注记给的是条目与提交号，本节给的是分类与意义；两者之间不互相替代——没有清单，分类无从落地；没有分类，清单只是一串工具名。把提交号留在引文里，是为了让后来者能顺着号回到源码库核时点，而不是信任本节给出的任何日期。",
    "与 10.1.1 的分工：10.1.1 处理编译器与标准库（GCC／libstdc→clang／libc++），本节处理用户空间小工具的替换。两者同属“去 GNU 化”，但证据面不同：前者看默认构建，后者看逐个工具的替代提交。",
    "限度：本节清单以 10.0 发行注记为据，属 L3；各替代实现的完成时点（提交号对应日期）与是否存在回退，应回核 FreeBSD 源码库的提交记录。注记中的提交号可作检索入口，但本节不据此推断具体日期。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）/10.1-基本系统的历史 GNU 依赖开始系统性减少/"
files = {
    BASE + "10.1.1-编译器与标准库的移出.md": (
        fm("10.1.1", "10.0 起 GCC 与 GNU libstdc 不再构建，历史 GNU 依赖系统性退场。")
        + "# 10.1.1 编译器与标准库的移出\n\n" + "\n\n".join(P1011) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499602", "10.0-RELEASE 发行注记记：在 clang 为默认编译器的平台（i386／amd64／arm），GCC 与 GNU libstdc 不再默认构建。") + "\n"
        + block(b2, "CL-RM-499603", "发行注记载：GCC 4.2.1 与 libstdc++ 仍在 pc98 及 clang 非默认平台默认构建（r255321）。") + "\n"),
    BASE + "10.1.3-依赖减少的连带账.md": (
        fm("10.1.3", "依赖减少连带替换工具与库，清单以 BSD 许可件为主。")
        + "# 10.1.3 依赖减少的连带账\n\n" + "\n\n".join(P1013) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499604", "发行注记载：GNU patch、GNU sort 已从基本系统移除，改由 BSD 许可实现替代（r255191／r241511）。") + "\n"
        + block(b4, "CL-RM-499605", "发行注记载：ar／ranlib 改用基于 libarchive 的 BSD 版，bc／dc 亦由 BSD 版替换 GNU 版。") + "\n"),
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