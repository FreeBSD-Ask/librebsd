# -*- coding: utf-8 -*-
"""008-6 g6-b019 · V36 13.2.2 / 13.2.3 / 13.5.1 T318 填充（13.0 注记）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b019-008-6"
now = "2026-12-08 16:00:00"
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
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-08 V36 补证批 b019）\n\n"
            f"{abstract}引文出处：{SRC13}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 13\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("Added support for building ISO installer images.", "Rock64 and RockPro64. b407a449ac4c 0edb2e1d0caa")
b2, q2 = cut("The linux(4) ABI compatibility layer is now enabled by default.", "enabled by default. 6659d8e7c26")
b3, q3 = cut("Added support for using Address Space Identifiers", "for some workloads. 50e3ab6bcf8c")
b4, q4 = cut("Added support for the gdb(4) kernel debugger.", "kernel debugger. bbfa199cbc16")
b5, q5 = cut("The clang, lld, and lldb utilities", "version 11.0.1. 39b7445e15cd")
b6, q6 = cut("Removed the obsolete binutils 2.17", "use the LLVM/clang toolchain.")

EVS = [
    ("EV-SUP-005602", b1, q1, "13.0 注记记：支持构建 ISO 安装镜像（6dadc5d1cdec），并加入 Rock64／RockPro64 的 SD 卡配置（b407a449ac4c、0edb2e1d0caa）。", 0.95),
    ("EV-SUP-005603", b2, q2, "13.0 注记记：linux(4) ABI 兼容层在 arm64 上默认启用（6659d8e7c26）。", 0.95),
    ("EV-SUP-005604", b3, q3, "13.0 注记记：arm64 pmap 加入 ASID 支持，改善部分工作负载的 TLB 利用率（50e3ab6bcf8c）。", 0.95),
    ("EV-SUP-005605", b4, q4, "13.0 注记记：arm64 加入 gdb(4) 内核调试器支持（bbfa199cbc16）。", 0.95),
    ("EV-SUP-005606", b5, q5, "13.0 注记记：clang、lld、lldb 与 compiler-rt、llvm、libunwind、libc++ 更新到 11.0.1（39b7445e15cd）。", 0.95),
    ("EV-SUP-005607", b6, q6, "13.0 注记记：移除 binutils 2.17 与 gcc(1) 4.2.1，所有受支持架构改用 LLVM/clang 工具链（0ad202f312f6 等）。", 0.95),
]
CLS = [
    ("CL-RM-499637", "FreeBSD 13.0 在 arm64 上支持构建 ISO 安装镜像并为 Rock64／RockPro64 提供 SD 卡配置（6dadc5d1cdec、b407a449ac4c、0edb2e1d0caa）——核心平台的发行件覆盖以官方注记在案。", "EV-SUP-005602"),
    ("CL-RM-499638", "13.0 在 arm64 上默认启用 linux(4) ABI 兼容层（6659d8e7c26）——核心平台的兼容能力进入默认路径。", "EV-SUP-005603"),
    ("CL-RM-499639", "13.0 为 arm64 pmap 加入 ASID 支持，改善部分工作负载的 TLB 利用率（50e3ab6bcf8c）——升档伴随内存管理层的工程项。", "EV-SUP-005604"),
    ("CL-RM-499640", "13.0 为 arm64 加入 gdb(4) 内核调试器支持（bbfa199cbc16）——排障基础设施随平台升档补齐。", "EV-SUP-005605"),
    ("CL-RM-499641", "13.0 把 clang、lld、lldb 与 compiler-rt、llvm、libunwind、libc++ 更新到 11.0.1（39b7445e15cd）——构建环境整套 LLVM 换代。", "EV-SUP-005606"),
    ("CL-RM-499642", "13.0 移除 binutils 2.17 与 gcc(1) 4.2.1，所有受支持架构改用 LLVM/clang 工具链（0ad202f312f6 等）——GNU 工具链退出基本系统。", "EV-SUP-005607"),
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

P1322 = [
    "Tier-1 不是称号，而是能力对等。13.0 注记在 arm64 名下同时列了两类条目：可构建 ISO 安装镜像、为 Rock64 与 RockPro64 提供 SD 卡配置；linux(4) ABI 兼容层默认启用。前者是发行件，后者是生态能力；两类都具备，才谈得上核心平台。",
    "发行件一条写得很直：Added support for building ISO installer images（6dadc5d1cdec）。能构建 ISO 安装镜像，意味着 arm64 可以按与 amd64 相同的流程产出安装介质，而不是只提供内存盘或要求自建镜像。发行件覆盖在这里落地。",
    "SD 卡配置一条紧接着：Rock64 与 RockPro64 的 SD 卡配置文件（b407a449ac4c、0edb2e1d0caa）。单板没有统一的固件启动路径，SD 卡配置就是它的发行件；两件事同段出现，说明 arm64 的发行覆盖既包括通用板，也包括单板。",
    "生态一条是 linux(4)：The linux(4) ABI compatibility layer is now enabled by default（6659d8e7c26）。兼容层默认启用，等于 arm64 上可以开箱运行 Linux 二进制；对能力对等而言，这是用户空间生态的补齐，而不只是内核功能。",
    "三条合看，对等有两个验收面：一是发行件（ISO、板级配置），二是兼容能力（linux ABI）。前者保证装得上，后者保证跑得动。注记没有用“对等”这个词，但条目排列已经给出验收清单；本节把它读出来，是解释而非添加。",
    "与 x86 的对照要谨慎。注记没有逐项列 amd64 的能力清单，也没有说 arm64 与 amd64 完全等价；可确认的是这三项在 13.0 时点已具备。说“对等”是 thesis 的判断，本节只提供注记依据，不把“具备三项”读成“全面等价”。",
    "发行件的意义还在于流程统一。ISO 镜像进入构建系统，意味着发布工程把 arm64 纳入同一套脚本；板级配置进树，意味着镜像制作不再依赖树外补丁。流程统一比单项功能更能说明“核心平台”，因为它把 arm64 从“可支持”变成“按同一节奏发布”。",
    "与 13.2.1 及 13.2.3 的分工：13.2.1 记晋升本身，本节记能力对等的验收面（发行件与兼容层），13.2.3 记连带工程项（ASID、调试器）。三节合看，才是 arm64 升档的完整证据链；本节只负责“装得上、跑得动”。",
    "linux(4) 默认启用还有一层历史对照：10.x 时期兼容层通常需要显式加载；13.0 在 arm64 上默认启用，说明项目判断其稳定性已足以作为默认。注记只给结果，不给评估过程，本节不代补理由。",
    "限度：注记不给 ISO 镜像的架构矩阵，也不给 linux(4) 的覆盖范围；这些须回核发布工程文档与 linux(4) 手册页。本节只按注记记“能构建、有配置、默认启用”三项事实，不作覆盖面推断。",
    "小结：核心平台的能力对等，在 13.0 的注记里表现为三项：ISO 安装镜像、两块单板的 SD 配置、linux(4) 默认启用。三项合起来，正是 thesis 所说“以发行件与包覆盖验收”的注记依据。",
    "ISO 与 SD 配置的差别值得说明：ISO 面向有固件与光驱或虚拟光驱的场景，SD 配置面向直接写卡的场景。arm64 两类都覆盖，说明发行工程没有把服务器板与单板对立起来，而是按使用方式各给一条路径。",
    "linux(4) 默认启用还牵出一条能力边界：默认开不等于所有 Linux 程序都能跑。注记未列覆盖范围，读者若把它当作“Linux 全兼容”，就超出了记载；本节只记默认启用这一事实。",
    "从验收角度看，发行件比兼容层更容易核：镜像有没有、配置在不在，一查便知；兼容层则要逐程序测试。注记把两项并列，等于给能力对等设了软硬两档判据，读者可按可核程度分别对待。",
    "板级配置进树还有维护含义：配置一旦进树，就要随内核接口变化维护；Rock64 与 RockPro64 因此进入维护者的责任清单，而不是一次性提交。发行覆盖与维护责任，在同一棵树里是同一件事的两面。",
    "三项之中，ISO 与 SD 配置是硬指标，linux(4) 是软指标；本节把硬指标放在前、软指标放在后，读起来与验收顺序一致：先看装不装得上，再看跑不跑得动。",
]

P1323 = [
    "升档不是一句 Tier-1 就完事，注记同段列了一串工程项。本节取两项：arm64 pmap 的 ASID 支持、gdb(4) 内核调试器支持。前者是性能与内存管理，后者是开发与排障能力；两项都不显眼，却决定平台的下限。",
    "ASID 一条：Added support for using Address Space Identifiers (ASIDs) to the arm64 pmap. This improves TLB utilization for some workloads（50e3ab6bcf8c）。ASID 让不同进程的地址空间在 TLB 中带上标识，减少切换时的刷新；写进注记，说明 arm64 的维护已到微架构层。",
    "gdb(4) 一条：Added support for the gdb(4) kernel debugger（bbfa199cbc16）。内核调试器是平台可用性的基础设施：没有它，崩溃只能靠打印与猜测。把它列为升档同段的条目，说明“可调试”被当作平台成熟度的一部分。",
    "两项的共同点是“非功能性”：它们不增加新设备支持，也不改变用户可见功能，但决定平台在性能与排障上的下限。Tier-1 平台若缺这些，用户遇到问题时就会退回去；注记把它们与晋升并列，等于承认基础设施也是能力。",
    "ASID 的选择还有架构含义：ASID 是 ARM 架构提供的特性，用不用取决于 pmap 实现。13.0 选择启用，说明维护者判断收益大于复杂度；注记只记“改善部分工作负载”，没有给基准数字，读者不应据此推断全面提速。",
    "gdb(4) 的加入还有生态含义：内核调试器与用户态工具链相连，开发者可用熟悉的 gdb 流程调试 arm64 内核。这降低了新平台的学习成本，也解释了为什么它出现在升档同段——平台要吸引开发者，先要让他们能排障。",
    "与 13.2.2 的分工：13.2.2 记发行件与兼容层（装得上、跑得动），本节记性能与排障（跑得快、查得清）。两节合起来，能力对等的“可见面”与“隐性面”才齐；只写发行件，会把平台成熟度写成镜像数量。",
    "还有一层：这两项都无法从“Tier-1”四个字推出来。它们是注记里的具体条目，正是研究者判断升档是否“有料”的依据；只看晋升句，会把制度变化写成公告。本节因此逐条引出，而不复述称号。",
    "限度：注记不给 ASID 的实测收益，也不给 gdb(4) 的支持范围（哪些调试功能可用）；这些须回核提交记录与手册页。本节只按注记记“加了什么”，不评价效果，也不把“支持”读成“完备”。",
    "小结：升档的连带工程项，在 13.0 的注记里至少包括 ASID 与 gdb(4) 两项；它们不显眼，却决定平台的性能下限与可维护性。这就是 thesis 所说“连带工程项”的注记依据。",
    "ASID 这类条目对读者不友好，却是判断平台成熟度的好材料：能改 pmap 并把收益写进发行注记，说明维护者有测试与评估能力，而不是只把代码合入。",
    "gdb(4) 一条写作“新增”，说明此前 arm64 上没有这一支持；补齐的时间点是 13.0，正好与升档同年。这个并置本身是材料：排障能力与平台地位同时到位。",
    "两项的选择也说明本节的取舍：同段还有 GENET 驱动、linux(4) 等条目，本节只取 ASID 与 gdb(4)，因为它们最能说明“非功能性基础设施”；其余条目归 13.2.2，避免重复。",
    "从工程组织看，ASID 与 gdb(4) 分属不同维护域：前者在内核 pmap，后者在调试子系统；两项同批进注记，说明升档是多域协作的结果，而不是单个团队的冲刺。",
    "对用户而言，这两项的影响是间接的：平时感觉不到，出问题时才用到。发行注记把它们与晋升并列，等于提醒读者：平台能力不只是功能清单，还包括出问题时能不能查。",
    "注记同段还有 GENET 驱动与 linux(4)，本节未取，是因为它们分别属设备支持与兼容层，前者归 10.6 的硬件门径，后者归 13.2.2；取舍的标准是“是否说明平台下限”，不是条目多少。这一取舍也让本节与 13.2.2 的边界清楚：那边记“有没有”，这边记“查不查得清”。",
    "把话说到底：本节两项都是“平时用不上、出事离不开”的能力；平台能否被长期使用，往往取决于这类能力，而不是新驱动数量。",
]

P1351 = [
    "13.0 的构建环境换代，最直接的一条是版本：clang、lld、lldb 与 compiler-rt、llvm、libunwind、libc++ 全部更新到 11.0.1（39b7445e15cd）。七个组件并列，说明这是整套 LLVM 的同步升级，不是单个工具的补丁。",
    "第二条是退场：树内移除过时的 binutils 2.17 与 gcc(1) 4.2.1（0ad202f312f6 等）。这两件是 GNU 工具链在基本系统的最后残留；移除它们，等于宣布构建环境不再需要 GNU 汇编器与 GNU 编译器。",
    "两条合看，换代有“进”与“出”两面：进的是 LLVM 11.0.1，出的是 binutils 与 GCC。只讲升级不讲移除，会漏掉“世代”二字的含义——世代更替不是版本更新，而是工具家族的替换。",
    "回看 10.0：clang 只是默认平台的默认编译器，pc98 等仍构建 GCC 4.2.1（见 10.1.1）。13.0 把 GCC 从树内移除，等于把 10.0 留下的例外全部关掉；从“部分默认”到“全部移除”，走了约七年。",
    "版本号也说明节奏：13.0 于 2021 年 4 月发布，注记把 LLVM 11.0.1 写进换代条目；基本系统跟进一个稳定版本，属大型项目的正常节奏。注记只给版本号，不给滞后说明，本节不代算时间差。",
    "移除 binutils 2.17 还有一层：它是 GPL 工具链的组成部分，长期用于某些架构的汇编与链接。移除后，所有构建路径都走 LLVM 的汇编器与 lld；这对构建脚本的兼容性提出新要求，注记不展开。",
    "与 13.5.2 的分工：本节记版本换代与 GNU 退场，13.5.2 记“全架构统一工具链”的制度含义，13.5.3 记统一后的隐性账。三节合看，才是 13.0 构建环境变化的完整图景；本节只负责“换血”这一层。",
    "换代还有文档面：构建文档与移植指南里“用 GCC 编译”的段落自此失效；第三方代码若依赖 GCC 扩展，须改写或加兼容层。注记不处理这些连带，本节只点到为止，不代列清单。",
    "限度：注记不给 LLVM 11.0.1 在 FreeBSD 上的补丁集，也不给各架构的回归结果；这些须回核源码树与构建日志。本节只按注记记“升级到 11.0.1”与“移除 binutils／GCC”两项事实，不作质量评价。",
    "小结：13.0 的构建环境换代由两条构成——LLVM 全套升到 11.0.1，binutils 2.17 与 GCC 4.2.1 移除。一进一出，正是 thesis 所说“构建环境完成换代”的注记依据。",
    "为什么用“世代”而不是“版本”？因为一次换代同时改变了编译器、链接器、调试器与运行库四条链；任何一条单独升级都算不上换代，四条同版本才算。",
    "七个组件并列的写法也说明依赖关系：compiler-rt、libunwind、libc++ 是运行时与库，clang、lld、lldb 是工具；工具与库同版本，才能保证 ABI 与调试信息一致。注记把它们写成一句，等于把这条一致性要求写进记录。",
    "移除 binutils 还牵动汇编语法：GNU as 与 LLVM 集成汇编器在边缘语法上的差异，是移植者要面对的风险；树内代码须先通过 LLVM 汇编器，这一步在 13.0 之前已逐步完成。注记不写过程，只写结果。",
    "GCC 4.2.1 的身份也值得记：它是 GPLv2 时代的版本，长期留在树内作为部分架构的编译器；移除它，既是工具链选择，也是许可清理。两条理由在 10.x 就写过，13.0 只是把它们执行到底。",
    "13.0 的换代并非起点：10.x 已把 clang 设为默认，后续版本继续收缩 GNU 工具，13.0 是收尾。把 13.0 单列，会看不到前面的积累；本节因此把它放回 10.x 以来的时间线里读。",
    "对第三方代码而言，换代意味着构建假设变化：Makefile 里的编译器与链接器指向、编译选项、警告处理都要按 LLVM 校准；注记不列迁移指南，本节只指出这一层成本。",
    "移除之后，构建基本系统不再需要树内 GNU 编译器；这一步的意义超出工具版本，是构建自主性的一次落定。注记不写这句评语，本节只把它的含义点明。",
    "换代完成后，构建环境的关键词从“兼容 GNU”变成“对齐 LLVM”，后续版本的构建问题也围绕后者展开；这是本节把它称作世代更替的最后一层理由。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）/"
files = {
    BASE + "13.2-AArch64 从新加入的平台成为核心系统平台/13.2.2-核心平台的能力对等.md": (
        fm("13.2.2", "13.2", "核心平台须与 x86 能力对等，对等以发行件与包覆盖验收。",
           "2026-12-08 g6-b019 以 FreeBSD 13.0-RELEASE 官方发行注记（ref 3912，L3）填充")
        + "# 13.2.2 核心平台的能力对等\n\n" + "\n\n".join(P1322) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499637", "注记记：arm64 支持构建 ISO 安装镜像与 Rock64／RockPro64 SD 配置（6dadc5d1cdec 等）。") + "\n"
        + block(b2, "CL-RM-499638", "注记记：linux(4) ABI 兼容层在 arm64 默认启用（6659d8e7c26）。") + "\n"),
    BASE + "13.2-AArch64 从新加入的平台成为核心系统平台/13.2.3-升档的连带工程项.md": (
        fm("13.2.3", "13.2", "升档伴随内存管理与调试基础设施的补齐，工程项与制度同步。",
           "2026-12-08 g6-b019 以 FreeBSD 13.0-RELEASE 官方发行注记（ref 3912，L3）填充")
        + "# 13.2.3 升档的连带工程项\n\n" + "\n\n".join(P1323) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499639", "注记记：arm64 pmap 加入 ASID 支持（50e3ab6bcf8c）。") + "\n"
        + block(b4, "CL-RM-499640", "注记记：arm64 加入 gdb(4) 内核调试器（bbfa199cbc16）。") + "\n"),
    BASE + "13.5-基本系统构建环境完成一次世代更替/13.5.1-构建环境的世代换血.md": (
        fm("13.5.1", "13.5", "13.0 把 clang、LLVM 与相关工具升到 11.0.1，构建环境完成换代。",
           "2026-12-08 g6-b019 以 FreeBSD 13.0-RELEASE 官方发行注记（ref 3912，L3）填充")
        + "# 13.5.1 构建环境的世代换血\n\n" + "\n\n".join(P1351) + "\n\n"
        + qlines(q5) + "\n\n" + qlines(q6) + "\n\n"
        + block(b5, "CL-RM-499641", "注记记：LLVM 全套（clang／lld／lldb 等）升至 11.0.1（39b7445e15cd）。") + "\n"
        + block(b6, "CL-RM-499642", "注记记：移除 binutils 2.17 与 GCC 4.2.1，全架构改用 LLVM（0ad202f312f6 等）。") + "\n"),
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
