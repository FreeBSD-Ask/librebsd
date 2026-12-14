# -*- coding: utf-8 -*-
"""008-6 g6-b020 · V36 13.4.1 / 13.4.2 T318 填充（13.0 注记 CPUTYPE 段）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b020-008-6"
now = "2026-12-08 17:00:00"
SRC13 = ("FreeBSD Project. FreeBSD 13.0-RELEASE Release Notes[EB/OL]. 2021"
         "[2026-12-08]. https://www.freebsd.org/releases/13.0R/relnotes/.")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='3912'").fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "&#" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref3912#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b020）\n\n"
            f"{abstract}引文出处：{SRC13}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 13\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("The default CPUTYPE for the i386 architecture", "Release Engineering team.")
b2, q2 = cut("The FreeBSD 13.0 code base continues to support older CPUs.", "need to build their own releases.")
b3, q3 = cut("Most applications need 64-bit atomics for proper operation.", "cannot be emulated in userland.")
b4, q4 = cut("As the majority of 32-bit testing is done by developers", "better coverage and user experience.")

EVS = [
    ("EV-SUP-005608", b1, q1, "13.0 注记记：i386 默认 CPUTYPE 由 486 改为 686，二进制默认要求 686 级 CPU，含发布工程制品。", 0.95),
    ("EV-SUP-005609", b2, q2, "13.0 注记记：代码基仍支持更老 CPU，但 486／586 级用户须自行构建发行版。", 0.95),
    ("EV-SUP-005610", b3, q3, "13.0 注记记：多数应用需 64 位原子操作，i486 可在内核模拟但无法在用户空间模拟。", 0.95),
    ("EV-SUP-005611", b4, q4, "13.0 注记记：多数 32 位测试由开发者在 64 位硬件用 lib32 与 COMPAT_FREEBSD32 完成，改为 i686 默认可改善覆盖。", 0.95),
]
CLS = [
    ("CL-RM-499643", "FreeBSD 13.0 把 i386 默认 CPUTYPE 从 486 改为 686，官方与发布工程二进制默认要求 686 级 CPU——32 位默认制品与老 CPU 分离。", "EV-SUP-005608"),
    ("CL-RM-499644", "13.0 代码基仍支持更老 CPU，但 486／586 级用户须自行构建发行版——官方承诺与自建支持分离。", "EV-SUP-005609"),
    ("CL-RM-499645", "13.0 注记以 64 位原子操作为边界：i486 可在内核模拟，但用户空间无法模拟——原生 32 位支持的技术下限以官方注记在案。", "EV-SUP-005610"),
    ("CL-RM-499646", "13.0 记 32 位测试主要在 64 位硬件以 lib32 与 COMPAT_FREEBSD32 完成，i686 默认可改善覆盖——兼容承诺转向库与模拟层。", "EV-SUP-005611"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:3912", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2021-04-13", "day", conf, now, now])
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

P1341 = [
    "13.0 的 32 位政策先落在默认值上：i386 的默认 CPUTYPE 从 486 改为 686。注记原文说得很直：The default CPUTYPE for the i386 architecture is now 686（instead of 486）。一句默认值变化，比任何档位声明都直接——发布工程产出的二进制从此要求 686 级 CPU。",
    "紧接着一句把范围点明：这意味着二进制默认要求 686 级 CPU，包括但不限于 FreeBSD 发布工程团队提供的二进制。把 releng 制品写进括号，说明影响面不是“自建者”，而是所有使用官方二进制的人。",
    "第二段引文给出分离的另一面：13.0 代码基仍支持更老的 CPU；需要 486 或 586 级的用户，须自行构建发行版。支持还在，但不再由官方二进制承诺——“档位下调”在这里表现为“自建”。",
    "为什么改默认值？注记在后面的段落给了理由：64 位原子操作、编译器优化与生态默认。本节只取“默认值与自建”两句，理由留给 13.4.2 与 13.5.3；分工清楚，避免同一段材料被三次使用。",
    "把两句并读，分离有两个层次：默认制品与老 CPU 分离（要求 686），官方支持与自建分离（486／586 须自建）。前者是二进制层面的分离，后者是支持责任层面的分离；两层合起来，才是 thesis 所说的“以支持档位下调实现”。",
    "与 11.x 的对照可以拉出时间线：11.x 章记 AArch64 进入发行体系、32 位仍在；13.x 章记 32 位开始与主体分离。从 11.0（2016）到 13.0（2021）五年，32 位从“仍在发行”走到“默认值上调、老 CPU 自建”。",
    "与 15.7.1 的衔接也要说明：13.0 上调默认值，15.0 退役 i386、armv6 与 32 位 powerpc；两步之间是 14.x。13.4 记第一步，15.7 记终点；本节不提前引用 15.0 的名单，只把 13.0 的默认值变化讲清楚。",
    "CPUTYPE 是构建参数，不是运行时开关。改默认值意味着新构建的二进制使用 i686 指令集；老 CPU 不是“降速运行”，而是无法执行。注记用 “require a 686-class CPU” 表述，把这一点写明，读者不应把它读成性能选项。",
    "这一变化也有发行工程的含义：官方二进制只有一套（686 级），自建者才可按 486／586 编译。发行件的数量减少，测试矩阵随之收缩——这一层归 13.4.3，本节只点到，不展开。",
    "限度：注记不给 i386 在 13.0 的用户规模，也不给自建发行版的操作步骤；这些须回核 handbook 与构建文档。本节只按注记记“默认值上调、官方二进制要求 686、老 CPU 须自建”三项事实，不作影响面估算。",
    "小结：32 位与主体的分离，在 13.0 的注记里以两条写出——默认 CPUTYPE 改为 686，486／586 用户须自建。支持没有断，但官方承诺的范围收窄了；这就是“支持档位下调”的具体形态。",
    "默认值的选择还牵涉编译器行为：CPUTYPE 决定指令集与内建函数的选择，i686 可用的指令更多，编译器优化空间更大。注记在后文以性能与诊断解释理由，本节只记默认值本身，不把理由提前。",
    "从发行件角度看，一套二进制服务多数用户是成本最优；为老 CPU 再出一套，会成倍增加构建与测试。13.0 的选择是把老 CPU 交给自建，把官方资源集中到主流平台。",
    "这也解释了注记的措辞：不是 drop support，而是 need to build their own releases。代码支持仍在，只是不再提供制品；措辞保留了余地，也划清了责任。",
    "再补一层时间线：默认值改变发生在 13.0，而 i386 的退役在 15.0；中间 14.x 仍在产出 686 级二进制。这条线说明“分离”不是一步，而是先收窄承诺、再结束支持。",
    "老 CPU 用户的选择也有限：要么自建发行版，要么停在旧版本，要么换硬件。注记只给第一条路，其余两条留给用户自己权衡；本节按注记只记第一条。",
    "对研究者而言，这条变化是观察“官方支持”定义的好材料：支持不是“代码能编译”，而是“官方提供制品并测试”。13.0 把定义从前者收到后者，这一步在 13.0 完成，定义换位至此落定。",
]

P1342 = [
    "分离之后，兼容承诺落在哪里？13.0 注记给了一条技术边界：多数应用需要 64 位原子操作；在 i486 上这些操作可由内核模拟，但不能在用户空间模拟。一句“cannot be emulated in userland”，把原生支持的边界划死。",
    "这条边界解释了为什么默认值要上调：不是嫌弃老 CPU，而是用户空间缺少 64 位原子操作会让应用出错。注记把原因写在 Default CPUTYPE Change 之下，属于“未来发行说明”性质的前瞻条目，而不是普通变更。",
    "第二条引文给出兼容路径：多数 32 位测试由开发者在 64 位硬件上使用 lib32 库、配合内核的 COMPAT_FREEBSD32 选项完成；这一变化因此能带来更好的覆盖与体验。承诺从“原生 32 位硬件”转到“64 位平台上的 32 位库与模拟层”。",
    "两层合看，分离后的承诺是“库与模拟层”：lib32 提供 32 位库，COMPAT_FREEBSD32 提供内核支持，二者都在 64 位平台上。老 32 位硬件不再是承诺对象；这正是 thesis 所说“限于库与模拟层”。",
    "“主体不再保证原生支持”这句话要小心读：13.0 代码基仍支持老 CPU（13.4.1 已引），但官方二进制与测试覆盖转向 686 与 64 位平台。支持与承诺不是一回事——代码在，承诺收窄；把两者混同，会误判 13.0 之后老硬件的处境。",
    "兼容层的选择也解释了测试逻辑：既然多数 32 位测试在 64 位硬件上做，把默认值统一到 686 反而让测试对象与发布对象一致。注记用 “ensures better coverage and user experience” 表述，落点在覆盖，不在性能。",
    "与 13.4.1 的分工：13.4.1 记默认值与自建，本节记兼容承诺的落点（库与模拟层），13.4.3 记工程后果（测试矩阵收缩、资源转向）。三节合看，32 位分离的制度面才完整；本节只负责“承诺在哪里”。",
    "与 15.7.1 的呼应也清楚：15.0 把 32 位应用支持明确交给 64 位平台的兼容模式；13.0 的 lib32 与 COMPAT_FREEBSD32 正是这条路的早期形态。两处相隔四年，说法一致：原生 32 位退，兼容层留。",
    "还有一层：兼容承诺的对象变了，文档责任也变。lib32 与 COMPAT_FREEBSD32 的说明写进 handbook 与手册页，原生 32 位硬件的安装文档不再更新；读者找资料时须按新对象找，而不是沿旧路径找。注记不写文档迁移，本节只点到。",
    "限度：注记不给 lib32 的覆盖范围，也不给 COMPAT_FREEBSD32 的性能代价；这些须回核手册页与测试报告。本节只按注记记“原子操作边界”与“lib32 测试路径”两项事实，不把它读成“32 位应用无差别可用”。",
    "小结：分离后的兼容承诺，落在 lib32 与 COMPAT_FREEBSD32 上；原生 32 位硬件不再被承诺。注记用两条技术事实写出这一转向——用户空间不能模拟原子操作，测试与覆盖转到 64 位平台。",
    "原子操作的边界不是抽象条款：它意味着某些程序在 i486 上根本无法正确运行，而不是慢一点。注记用 for proper operation 点明，这与性能优化是两回事。",
    "lib32 的角色也值得说明：它让 64 位系统能运行 32 位二进制，库由 64 位平台构建；对用户而言，这是兼容的实际载体，而不是原生的 32 位系统。",
    "COMPAT_FREEBSD32 是内核选项，说明兼容需要内核配合，不是纯用户态方案。注记把它与 lib32 并列，等于给出兼容承诺的两个支点：用户态有库，内核态有选项。",
    "测试路径与承诺路径重合，是这条政策的巧妙处：开发者日常测试的环境，就是兼容承诺所覆盖的环境；承诺之外的组合（老 32 位硬件）自然不再被测试。",
    "还有一层制度含义：兼容承诺从“硬件”转向“接口”。lib32 与 COMPAT_FREEBSD32 承诺的是二进制接口，不是某类 CPU；接口稳定，承诺便可长期维持。",
    "把两节并读，13.4 的分离其实是“承诺重写”：默认制品、测试覆盖、文档对象三处同时转向，只有代码支持留在原处。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）/"
files = {
    BASE + "13.4-传统 32 位世界与主体系统开始明显分离/13.4.1-32 位与主体分离.md": (
        fm("13.4.1", "13.4", "传统 32 位世界与主体系统分离，分离以支持档位下调实现。",
           "2026-12-08 g6-b020 以 FreeBSD 13.0-RELEASE 官方发行注记（ref 3912，L3）填充")
        + "# 13.4.1 32 位与主体分离\n\n" + "\n\n".join(P1341) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499643", "注记记：i386 默认 CPUTYPE 486→686，官方二进制默认要求 686 级 CPU。") + "\n"
        + block(b2, "CL-RM-499644", "注记记：486／586 用户须自建发行版，官方二进制不再覆盖。") + "\n"),
    BASE + "13.4-传统 32 位世界与主体系统开始明显分离/13.4.2-分离后的兼容承诺.md": (
        fm("13.4.2", "13.4", "分离后兼容承诺限于库与模拟层，主体不再保证原生支持。",
           "2026-12-08 g6-b020 以 FreeBSD 13.0-RELEASE 官方发行注记（ref 3912，L3）填充")
        + "# 13.4.2 分离后的兼容承诺\n\n" + "\n\n".join(P1342) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499645", "注记记：64 位原子操作在 i486 可由内核模拟、用户空间不可模拟。") + "\n"
        + block(b4, "CL-RM-499646", "注记记：32 位测试主要走 64 位平台 lib32＋COMPAT_FREEBSD32。") + "\n"),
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
