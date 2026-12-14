# -*- coding: utf-8 -*-
"""008-6 g6-b027 · V36 11.2.1 / 11.2.2 T318 填充（2016 Journal ThunderX 文，ref 1793）。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b027-008-6"
now = "2026-12-09 00:20:00"
SRC = ("FreeBSD Journal[J]. 2016(5/6). （BODEK Z., MACEK W. FreeBSD on Cavium ThunderX system on a chip）"
       "[2026-12-08].")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(bi, a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='1793' and block_index=?", [bi]).fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref1793#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b027）\n\n"
            f"{abstract}引文出处：{SRC}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 11\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("22", "A typical CN88XX boot scenario starts with the", "Cavium Unified Extensible")
b2, q2 = cut("22", "Hence the next step in the FreeBSD", "needed to be made.")
b3, q3 = cut("34", "The advanced architecture of ThunderX offers", "separate internal PCIe controller.")
b4, q4 = cut("34", "The last thing", "as well.")

EVS = [
    ("EV-SUP-005632", b1, q1, "2016 文章记：CN88XX 启动自片上 Boot ROM，经 BL1（SPI FLASH）、BL2、BL3，控制权交给 Cavium UEFI bootloader。", 0.9),
    ("EV-SUP-005633", b2, q2, "同文记：loader(8) 在 UEFI 运行时环境执行，取内核并跳入；ThunderX 用原生 ARM64 loader，几乎不需修改。", 0.9),
    ("EV-SUP-005634", b3, q3, "同文记：ThunderX 有 200 多内部 PCIe 端点，为免巨大设备树分为三 zone、各由一内部 PCIe 控制器管理。", 0.9),
    ("EV-SUP-005635", b4, q4, "同文记：驱动最后提供中断映射，当前只支持 MSI／MSI-X，且 ITS 需若干 quirk。", 0.9),
]
CLS = [
    ("CL-RM-499667", "2016 年《FreeBSD Journal》记 CN88XX 的启动链为 Boot ROM→BL1（SPI FLASH）→BL2→BL3→Cavium UEFI，FreeBSD 从固件之后接手——新架构启动链的固件段由 SoC 厂商提供。", "EV-SUP-005632"),
    ("CL-RM-499668", "同文记 loader(8) 在 UEFI 运行时环境执行、取内核并跳入，ThunderX 使用原生 ARM64 loader 几乎不需修改——引导器一侧复用既有框架。", "EV-SUP-005633"),
    ("CL-RM-499669", "同文记 ThunderX 的 200 多个内部 PCIe 端点分为三 zone、各由一内部控制器管理，以避免巨大设备树——总线侧移植按板级拓扑进行。", "EV-SUP-005634"),
    ("CL-RM-499670", "同文记驱动最后提供中断映射，当前仅支持 MSI／MSI-X 且 ITS 需 quirk——中断侧移植须处理 ARM 特有机制。", "EV-SUP-005635"),
]

for ev, bid, q, fact, conf in ([] if SKIP_S3 else EVS):
    assert c.execute("select count(*) from evidence where evidence_id=?", [ev]).fetchone()[0] == 0
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:1793", f"block:references_fulltext:{bid}", q, "en", fact, "quote", "2016-06-01", "month", conf, now, now])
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

P1121 = [
    "x86 的启动链是 BIOS 或 UEFI 到 boot0／boot1，再到 loader，最后进内核；ARMv8 服务器板的启动链多了一层固件链。2016 年 Journal 的 ThunderX 文章把它逐段写出：Boot ROM、BL1（SPI FLASH）、BL2、BL3、Cavium UEFI、loader(8)、kernel。",
    "引文 A：A typical CN88XX boot scenario starts with the on-chip Boot ROM…… 这段的关键词是 BL1／BL2／BL3：三级固件由芯片厂商提供，操作系统无权改动；FreeBSD 的起点是这套固件跑完之后。",
    "因此“差异落在固件”不是修辞：x86 的固件由主板厂商提供，ARMv8 服务器板的固件由 SoC 厂商提供；两者都叫 UEFI，但交付方与更新方式不同。FreeBSD 只能在其后接 loader。",
    "引文 B：loader(8) 在 UEFI 运行时环境中执行，负责取内核并跳入；ThunderX 使用原生的 ARM64 loader，几乎不需修改。这句把“引导器”一侧写清楚：loader 是 FreeBSD 自己的代码，架构换了但角色不变。",
    "“几乎不需修改”值得注意：它说明 11.0 的 arm64 支持复用了既有 loader 框架，而不是另写一套引导器。启动链的差异因此集中在固件与平台初始化，而不是 loader 逻辑。",
    "与 x86 的对照还可以细一层：x86 有 BIOS 与 UEFI 两条 legacy 路径，ARMv8 服务器板一般只有 UEFI；少了 legacy，启动链更短，但固件依赖更强。",
    "设备树（DTB）是另一处差异：引文提到内核需要 DTB、内存区域、内核位置等信息；x86 靠 ACPI 与固件表，ARM 靠 DTB。FreeBSD 在 arm64 上要同时处理两者：服务器板走 UEFI／ACPI，单板走 DTB。这是架构分歧的延伸。",
    "与 11.2.2 的分工：本节记启动链（固件到 loader 到内核），11.2.2 记设备模型（PCIe 与中断）。两节都从同一篇 ThunderX 文章取料，但一个讲怎么启动，一个讲怎么认设备。",
    "与 11.1.3 的关系：11.1.3 记发行门槛（Tier-1），本节记门槛背后的启动技术。Tier-1 要求能启动，启动链的每一段都是验收对象。",
    "限度：文章讲的是 Cavium ThunderX 一条板级路径，不代表所有 arm64 平台；其他 SoC 的固件链可能不同。本节只按文章记“Boot ROM 到 BL1—BL3 到 UEFI 到 loader”与“loader 复用”两项事实。",
    "小结：新架构的启动链与 x86 不同，差异落在固件（三级固件由 SoC 厂商提供）与引导器（loader 在 UEFI 运行时环境中执行）。启动链的架构分歧，在 2016 年的 ThunderX 文章里有逐段记载。",
    "三级固件的命名也说明责任分层：BL1 在 SPI FLASH，BL2 与 BL3 由它加载，最后交给 UEFI。每一级都可独立更新或损坏，FreeBSD 无法介入；这解释了为什么 ARM 服务器板的变砖风险与 x86 不同。",
    "UEFI 运行时环境这个说法也有技术含量：loader 不是在裸机上跑，而是在固件提供的运行环境里跑；它调用固件的块设备与内存服务取内核。x86 的 loader 也能这样跑，但 ARM 上它是唯一路径。",
    "DTB 与 ACPI 的并存值得再说一句：服务器板走 UEFI 与 ACPI，单板走 DTB；loader 要能把两种描述交给内核。这一层在文中只是一句，但它是架构分歧落到软件的具体位置。",
    "启动链的长度也影响调试：固件阶段出错，FreeBSD 看不到；loader 阶段出错，可以用 loader 命令排查；内核阶段出错，才轮到 ddb。分段责任决定了排障工具的分段。",
    "ThunderX 的参考平台地位让这条启动链成为 11.0 的主路径；其他板子要进发行，先要证明自己的固件链能被 loader 接上。这是 11.1.3 门槛的技术底。",
    "对读者而言，这一节的价值是把支持 arm64 拆成可检查的段：固件是谁的、loader 是谁的、DTB 从哪来。三问答完，才谈得上启动支持；每一问都能在 11.0 的发行验收里找到对应项，也能在失败时定位责任段。",
    "loader 与 UEFI 的关系还有一层：loader 依赖固件的控制台协议输出菜单；ARM 服务器板的 UEFI 若实现不全，loader 的交互会先出问题。这类问题在文中未提，但属同一层依赖。",
    "启动链的固件段也解释了为什么 ARM 平台的虚拟化测试要单独提供 UEFI 固件：QEMU 上要另给 QEMU_EFI.fd，否则 loader 无处可跑。文中给 QEMU 的步骤正是这样。这条依赖链也解释了为什么 arm64 的支持进度常由固件质量决定：固件不稳，loader 与内核再完善也无从启动。",
]

P1122 = [
    "启动之后是认设备。2016 年 ThunderX 文章把设备模型的移植要点写在 PCIe 与中断两段：PCIe 树由 Cavium UEFI 配置，驱动只需读 BAR、登记资源；中断只支持 MSI／MSI-X，且 ITS 需要 quirk。",
    "引文 A（PCIe zones）：ThunderX 有 200 多个内部 PCIe 端点；为避免生成巨大的设备树，这些端点被分到三个 zone，每个 zone 由一个内部 PCIe 控制器管理。",
    "这段说明总线一侧的移植不是改驱动名字，而是理解板级的拓扑：zone 划分、内部与外部控制器、枚举方式。x86 的 PCIe 拓扑由固件枚举，ARM 服务器板则可能把外部控制器挂在内部总线上。",
    "引文 B（中断）：驱动最后提供中断映射；当前只支持 MSI 或 MSI-X，且 ITS 需要一些 quirk。ITS 是 ARM GIC 的中断翻译服务，x86 没有对应物——这就是中断一侧的架构差异。",
    "两条合看，设备模型的移植面覆盖总线与中断：总线侧要处理 zone 与枚举，中断侧要处理 ITS 与 MSI。thesis 说须重写绑定层，在 ThunderX 上表现为按板级拓扑写绑定，而不是改通用层。",
    "资源管理也值得说：驱动读 BAR 后在 rman(9) 中标记已用，再返回结果；这是 FreeBSD 既有资源管理器的用法，说明移植尽量复用通用机制，只在新拓扑处写胶水。",
    "未初始化的驱动（如 NIC 的 Virtual Functions）要手动分配总线空间并配置 BAR；这条补充说明“固件配置好一切”并非绝对，SR-IOV 场景仍需驱动介入。",
    "与 11.2.1 的分工：11.2.1 记启动链，本节记设备模型；两节合看才是从加电到可用的完整路径。与 11.1.3 的关系：Tier-1 的网络支持验收，落到本节的中断与总线细节。",
    "与 10.6 的呼应：10.6 记 x86 侧的新硬件门径（驱动与固件），本节记 ARM 侧的板级移植；两侧的共同点是门径不止一条，差别在 x86 以设备为单位，ARM 以板为单位。",
    "限度：文章只讲 ThunderX 的 PCIe 与中断，未覆盖其他 SoC；也未给 ITS quirk 的具体内容。本节只按文章记“zone 划分”与“MSI／MSI-X 加 ITS quirk”两项事实。",
    "小结：设备模型的移植要点，在 ThunderX 上是两条：PCIe 按 zone 划分并复用 rman，中断只支持 MSI／MSI-X 且 ITS 需 quirk。总线与中断两面都须按板级重写绑定层。",
    "PCIe zone 的设计还有一个背景：ThunderX 把大量设备集成在片内，若不分区，设备树会膨胀到不可维护；分区后，每个 zone 像一个独立总线，枚举与资源分配都可分段。",
    "外部控制器挂在内部总线上这一点也不直观：它意味着外接 PCIe 在软件看来仍是内部设备，枚举方式与真正的根复合体不同。移植者若按 x86 的根复合体模型写，就会错。",
    "ITS 的角色值得补一句：GICv3 的 ITS 把 MSI 消息翻译成中断 ID，驱动要配置 ITS 表；x86 的 MSI 由 APIC 处理，没有这层翻译。quirk 二字背后是两套中断架构的差异。",
    "复用 rman 的选择说明 FreeBSD 的移植策略：通用资源管理器不动，只在新总线拓扑处写绑定；这样移植面被压在板级代码里，通用层保持稳定。",
    "SR-IOV 的例外也提示：固件配置并非万能，虚拟功能需要驱动自己分配总线空间；这类边角场景往往是移植后期才暴露的问题。",
    "与 11.6 的历史平台退出可以对照：平台退出时，这类板级绑定代码先失维护，再被删除；移植的每一行胶水都有生命周期。",
    "设备树与 PCIe 的关系也值得一提：ThunderX 的片内设备靠 DTB 描述，外部设备靠枚举；两条路径并存，绑定层要同时处理。这一层在文中由 zone 段落间接体现。",
    "中断映射的 quirk 还有维护含义：ITS 的行为随固件版本变化，quirk 表要跟着更新；这类代码没有通用解，只能按板维护。",
    "对发行而言，设备模型的移植质量决定装完能不能用：网卡起不来，Tier-1 的网络验收就过不了。这一层把本节与 11.1.3 直接连起来，也是平台能否进入发行名单的硬条件。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）/11.2-新架构要求重新思考启动、设备与用户空间连续性/"
files = {
    BASE + "11.2.1-启动链的架构分歧.md": (
        fm("11.2.1", "11.2", "新架构的启动链与 x86 不同，差异落在固件与引导器。",
           "2026-12-09 g6-b027 以 2016《FreeBSD Journal》ThunderX 文（ref 1793，L3）填充")
        + "# 11.2.1 启动链的架构分歧\n\n" + "\n\n".join(P1121) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499667", "文章记：Boot ROM→BL1（SPI FLASH）→BL2→BL3→Cavium UEFI，FreeBSD 从固件后接手。") + "\n"
        + block(b2, "CL-RM-499668", "文章记：loader(8) 在 UEFI 运行时执行，原生 ARM64 loader 几乎不需修改。") + "\n"),
    BASE + "11.2.2-设备模型的移植要点.md": (
        fm("11.2.2", "11.2", "设备模型须重写绑定层，移植面覆盖中断与总线。",
           "2026-12-09 g6-b027 以 2016《FreeBSD Journal》ThunderX 文（ref 1793，L3）填充")
        + "# 11.2.2 设备模型的移植要点\n\n" + "\n\n".join(P1122) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499669", "文章记：200 多内部 PCIe 端点分三 zone、各由一内部控制器管理。") + "\n"
        + block(b4, "CL-RM-499670", "文章记：中断映射仅 MSI／MSI-X，ITS 需 quirk。") + "\n"),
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