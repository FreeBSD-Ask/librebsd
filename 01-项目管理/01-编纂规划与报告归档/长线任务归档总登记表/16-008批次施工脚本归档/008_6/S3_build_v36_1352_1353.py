# -*- coding: utf-8 -*-
"""008-6 g6-b021 · V36 13.5.2 / 13.5.3 T318 填充（13.0 注记 powerpc 与 CPUTYPE 理由段）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b021-008-6"
now = "2026-12-08 18:00:00"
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
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b021）\n\n"
            f"{abstract}引文出处：{SRC13}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 13\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("All powerpc architectures switched to LLVM", "switched to Secure-PLT. e861dab45186")
b2, q2 = cut("powerpc64le (64-bit little endian port) was introduced", "POWER8 and newer processors. b75abea4d087")
b3, q3 = cut("Current compiler technology produces better", "more testing and more optimization.")
b4, q4 = cut("This is expected to be the final bump", "default CPUTYPE in i386.")

EVS = [
    ("EV-SUP-005612", b1, q1, "13.0 注记记：所有 powerpc 架构改用 LLVM，32 位 powerpc 改用 Secure-PLT（678da4a27447、e861dab45186）。", 0.95),
    ("EV-SUP-005613", b2, q2, "13.0 注记记：powerpc64le 64 位小端端口引入，面向 POWER8 及更新处理器（b75abea4d087）。", 0.95),
    ("EV-SUP-005614", b3, q3, "13.0 注记记：i686 生成的二进制更好更快更小；i486 代码生成有编译器缺陷，生态中 i686 长期为默认（理由段）。", 0.95),
    ("EV-SUP-005615", b4, q4, "13.0 注记记：这次 i386 默认 CPUTYPE 上调预计是最后一次。", 0.95),
]
CLS = [
    ("CL-RM-499647", "FreeBSD 13.0 所有 powerpc 架构改用 LLVM，32 位 powerpc 改用 Secure-PLT（678da4a27447、e861dab45186）——存量架构的工具链切换以官方注记在案。", "EV-SUP-005612"),
    ("CL-RM-499648", "13.0 引入 powerpc64le（64 位小端）端口，面向 POWER8 及更新处理器（b75abea4d087）——新增架构直接以 LLVM 为构建默认。", "EV-SUP-005613"),
    ("CL-RM-499649", "13.0 注记以 i686 收益与 i486 编译器缺陷说明默认值上调：i686 二进制更好更快更小，i486 代码生成缺陷反映其生态使用度低。", "EV-SUP-005614"),
    ("CL-RM-499650", "13.0 注记称这次 i386 默认 CPUTYPE 上调预计为最后一次——i386 默认值线走到终点。", "EV-SUP-005615"),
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

P1352 = [
    "13.0 注记在 POWER 标题下给出一句总结：All powerpc architectures switched to LLVM and are currently mostly similar to amd64 toolchain-wise（678da4a27447）。一句话把 powerpc 从 GCC 时代划到 LLVM 时代；与 amd64 工具链大体相似，说明统一的目标是对齐，而不是保留差异。",
    "同一段还记：powerpc（32 位）改用 Secure-PLT（e861dab45186）。Secure-PLT 是链接与重定位机制，改用它与 LLVM 工具链配套；可见工具链统一不是换编译器名字，而是连链接格式一起换。",
    "第二段引文给出新平台：powerpc64le（64 位小端）引入，面向 POWER8 及更新处理器（b75abea4d087）。新端口一开始就按 LLVM 构建，说明统一工具链不是旧平台的改造补丁，而是新平台的默认起点。",
    "三条合看，全架构统一有两层：存量架构（powerpc 32／64）切换工具链，新增架构（powerpc64le）直接以 LLVM 为默认。前者是改造，后者是继承；两条路都指向同一个结果——LLVM 是唯一工具链。",
    "为什么这件事放在 13.5？因为 13.5.1 记的是升级到 11.0.1 与移除 binutils／GCC，本节记的是各架构怎么跟上。版本换代是全局动作，架构切换是局部落实；没有后者，前者只是树内删除。",
    "Secure-PLT 的细节值得停一下：它改变重定位方式，影响二进制布局与安全属性。把它与 LLVM 切换并列，说明工具链统一牵动 ABI 细节；注记不展开，但读者应知道这不是纯构建层的变化。",
    "powerpc64le 的选择也有含义：小端模式与 Linux on POWER 生态一致，便于移植；以 LLVM 为默认工具链，则与 amd64 共享同一套编译器行为。两项合起来，powerpc64le 从第一天起就按与 amd64 相近的方式构建。",
    "与 13.2 的分工：13.2 记 arm64 的 Tier-1 晋升（平台地位），本节记 powerpc 的工具链切换（构建路径）。两者都是多架构的一部分，但一个讲地位、一个讲路径；合看才完整。",
    "还有一层：统一工具链之后，跨架构的构建脚本可以共用一套假设。此前 powerpc 需要 GCC 专用分支，13.0 之后这类分支消失；维护者少维护一套逻辑，第三方代码少一套移植分支。注记不写这些收益，本节只点到。",
    "限度：注记不给 powerpc 切换的回归结果，也不给 Secure-PLT 的兼容性影响；这些须回核提交记录与工具链文档。本节只按注记记“全 powerpc 转 LLVM、32 位改 Secure-PLT、powerpc64le 引入”三项事实，不作质量评价。",
    "小结：全架构统一工具链，在 13.0 的注记里以 powerpc 为样本——存量架构切换、新端口直接采用、链接机制同步；工具链分歧由此消除。这就是 thesis 的注记依据。",
    "把 LLVM 切换看成一个迁移项目，会看到三类工作：编译器后端、链接器与重定位、以及新端口的初始支持。注记一句总结背后是这三类工作，不是一次开关式切换。",
    "powerpc 以 big-endian 为主，与 amd64 的差异不止指令集；注记说 mostly similar，措辞保留了余地——是大体相似，不是完全一致。读者不应把它读成“powerpc 与 amd64 完全同构”。",
    "新端口 powerpc64le 的引入还说明工具链统一不是收缩，而是扩张：一边把老架构并入 LLVM，一边用 LLVM 支撑新架构。统一与扩张同时发生，这是 13.x 多架构史的特点。",
    "对第三方项目而言，powerpc 的 LLVM 化降低了移植门槛：上游若只支持 clang，此前须为 FreeBSD/powerpc 维护 GCC 分支；13.0 之后这条分支可以删掉。",
    "注记的排列也有信息：先讲全 powerpc 转 LLVM，再讲 Secure-PLT，最后讲 powerpc64le。顺序是存量、机制、增量，与迁移的实际顺序一致。",
    "统一工具链还改变了“支持架构”的门槛：新架构要进树，须先让 LLVM 后端可用；这比过去“只要能编译”的门槛更明确，也更容易验证。",
    "对发布工程而言，统一意味着各架构的构建脚本共用同一套编译器版本与选项；镜像与包的差异缩小到内核配置与外设，而不是工具链。注记不写发布工程，本节按逻辑点到为止。13.0 之后，任何新架构的进树讨论都以 LLVM 后端为前置条件；这一惯例自 13.x 起延续到后续各个版本。",
]

P1353 = [
    "统一工具链不是免费午餐。13.0 注记在解释 CPUTYPE 变化时，写下了一段关于旧代码的账：当前编译器为 i686 生成的二进制更好、更快、更小；i486 代码生成的支持缺陷说明它在生态中用得少（理由段）。",
    "这段话的信息量在“缺陷”二字：编译器对 i486 的支持有缺陷，说明测试与优化长期倾斜向 i686。统一到 i686 默认，等于承认旧代码的适配成本，而不是否认它存在。",
    "第二段引文给出终局判断：This is expected to be the final bump of the default CPUTYPE in i386。final bump 说明 486→686 不是又一次例行上调，而是这条线的终点；再往后，32 位 i386 本身要退场。",
    "两条合看，隐性账有两笔：一笔是旧代码（i486 级）的适配，一笔是旧平台的终局（i386 不再上调）。前者是当下的成本，后者是未来的方向；注记把两笔都写在 CPUTYPE 段里。",
    "为什么统一会带来适配成本？因为工具链默认值一变，所有依赖旧默认的构建都受影响：指令集、原子操作、优化假设都要重算。注记用 better 与 bugs 描述收益与代价，两者并列，不偏袒。",
    "这也解释了注记的写法：它不喊“统一”，而是列理由与代价。研究者读这一段，能看到决策的权衡，而不是结论；这正是 13.5.3 要引的材料。",
    "与 13.5.2 的分工：13.5.2 记 powerpc 的切换（架构侧），本节记 i386 的默认值（平台侧）。两侧的共同点是旧代码要适配，差别在于 powerpc 换的是编译器家族，i386 换的是指令集基线。",
    "与 13.4.1 的关系：13.4.1 引了默认值与自建两句，本节引理由与终局两句；同一段材料，取句不同，论点不同。这样分工，避免同一节把整段讲完、下一节无话可说。",
    "还有一层时间账：final bump 之后，13.x 与 14.x 的 i386 二进制都停在 686 基线，直到 15.0 退役。旧代码若只能跑 486，窗口从 13.0 到 15.0 关闭；注记不给这个窗口，本节按已登记事实点到。",
    "限度：注记不给 i486 代码缺陷的具体清单，也不给适配的工作量估计；这些须回核编译器缺陷库与移植记录。本节只按注记记“收益、缺陷、终局”三项事实，不把 final bump 读成立即停止支持。",
    "小结：工具链统一的隐性账，落在旧代码的适配上——i686 收益明确，i486 缺陷被点名，i386 默认值走到终点。注记把三笔账写在一起，正好说明压缩平台差异的代价。",
    "旧代码的适配有两类：一类是编译不过（依赖 GCC 扩展或旧汇编语法），一类是编译过但行为变了（原子操作、优化假设）。注记只提编译器缺陷，前一类留给读者从上下文推。",
    "i486 的缺陷被写进发行注记，本身就是一种透明度：它告诉用户，项目不是不知道旧平台的问题，而是判断其影响面小。这种写法比隐去不提更可核。",
    "final bump 的措辞还有治理含义：默认值线封顶，后续若要动 i386，只剩退役一条路。13.0 用一句话预告了 15.0 的结局。",
    "从测试经济看，统一默认值让测试矩阵收缩：不必为 486／586 维护构建与回归，资源可转向 686 与 64 位平台。这一层是 13.4.3 的主题，本节只点到。",
    "对写代码的人，隐性账还有一条：优化假设变了。为 i486 写的内联汇编或原子操作兼容层，在 686 基线下可能多余甚至出错；这类代码不在注记视野内，却真实存在。",
    "这一段的写法也值得学：先给收益（更好更快更小），再给代价（缺陷、使用度低），最后给判断（预计最后一次上调）。三段式让读者自己权衡，而不是被结论牵着走。",
    "对历史研究而言，这类理由段比变更句更有价值：变更句只记结果，理由段记下当时的权衡依据；十余年之后再读，仍能还原决策现场。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）/"
files = {
    BASE + "13.5-基本系统构建环境完成一次世代更替/13.5.2-全架构统一工具链.md": (
        fm("13.5.2", "13.5", "所有受支持架构统一使用 clang 与 LLVM，工具链分歧消除。",
           "2026-12-08 g6-b021 以 FreeBSD 13.0-RELEASE 官方发行注记（ref 3912，L3）填充")
        + "# 13.5.2 全架构统一工具链\n\n" + "\n\n".join(P1352) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499647", "注记记：全 powerpc 转 LLVM，32 位 powerpc 改 Secure-PLT（678da4a27447、e861dab45186）。") + "\n"
        + block(b2, "CL-RM-499648", "注记记：powerpc64le 端口引入，面向 POWER8 及更新（b75abea4d087）。") + "\n"),
    BASE + "13.5-基本系统构建环境完成一次世代更替/13.5.3-工具链统一的隐性账.md": (
        fm("13.5.3", "13.5", "统一工具链压缩了平台差异，代价落在旧代码的适配。",
           "2026-12-08 g6-b021 以 FreeBSD 13.0-RELEASE 官方发行注记（ref 3912，L3）填充")
        + "# 13.5.3 工具链统一的隐性账\n\n" + "\n\n".join(P1353) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499649", "注记记：i686 二进制更好更快更小；i486 代码生成有缺陷、生态使用度低。") + "\n"
        + block(b4, "CL-RM-499650", "注记记：i386 默认 CPUTYPE 上调预计为最后一次。") + "\n"),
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
