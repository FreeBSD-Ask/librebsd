# -*- coding: utf-8 -*-
"""008-6 g6-b015 · V36 10.3.1 / 10.4.1 / 10.5.1 T318 填充。"""
import duckdb
import os

SKIP_S3 = os.environ.get("SKIP_S3") == "1"
HC = "04-现代研究文献/historical_claims.duckdb"
RT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
c = None if SKIP_S3 else duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
BATCH = "supp-V36-b015-008-6"
now = "2026-12-09 02:00:00"
SRC_NOTE = ("FreeBSD Project. FreeBSD 10.0-RELEASE Release Notes[EB/OL]. 2014-01-20"
            "[2026-12-09]. https://www.freebsd.org/releases/10.0R/relnotes/.")
DISC = ("以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。")


def cut(a, b):
    bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='4091'").fetchone()
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "&#" not in q
    return bid, q


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid, cid, abstract):
    return (f"<!-- DOC_MINE: ref4091#{bid} -->\n"
            f"**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；2026-12-09 V36 补证批 b015）\n\n"
            f"{abstract}引文出处：{SRC_NOTE}；引文按 L3 纪律：{DISC}\n")


def fm(sub, sec, thesis, note):
    return ("---\nstatus: filled\nvolume: 36\nchapter: 10\n"
            f"section: {sec}\nsubsection: {sub}\nthesis: {thesis}\ndesigned_at: 2026-11-06\n"
            f"section_note: |-\n  {note}\n---\n")


b1, q1 = cut("The pkg_add, pkg_create", "to install binary packages.")
b2, q2 = cut("If upgrading from a previous FreeBSD release", "new format. (r257444)")
b3, q3 = cut("The BSD Hypervisor, bhyve(8) is included", "lower-end Atom CPUs. (r245652)")
b4, q4 = cut("virtio(4) support has been added.", ", and PCI.")
b5, q5 = cut("BIND has been removed from the base system.", "functionality with DNSSEC.")
b6, q6 = cut("With this change, nslookup and dig", "dns/bind-tools port. (r255949)")

EVS = [
    ("EV-SUP-005578", b1, q1, "10.0-RELEASE 注记记：pkg_add 等六个旧包工具已移除，pkg(7) 成为安装二进制包入口。", 0.95),
    ("EV-SUP-005579", b2, q2, "注记记：自旧版升级须先运行 pkg2ng 转换包数据库（r257444）。", 0.95),
    ("EV-SUP-005580", b3, q3, "注记记：bhyve(8) 随 FreeBSD 提供，需 VT-x 与 EPT，Nehalem 及以后支持、低端 Atom 不支持（r245652）。", 0.95),
    ("EV-SUP-005581", b4, q4, "注记记：virtio(4) 支持加入，含磁盘、网络、内存气球与 PCI 的 BSD 许可净室实现（r227652）。", 0.95),
    ("EV-SUP-005582", b5, q5, "注记记：BIND 移出基本系统，导入 NLnet Labs 维护的 unbound(8) 提供本地 DNS 与 DNSSEC。", 0.95),
    ("EV-SUP-005583", b6, q6, "注记记：nslookup 与 dig 不再属基本系统，改用 host(1)／drill(1) 或安装 dns/bind-tools（r255949）。", 0.95),
]
CLS = [
    ("CL-RM-499606", "FreeBSD 10.0 移除 pkg_add／pkg_create／pkg_delete／pkg_info／pkg_updating／pkg_version 六个旧工具，pkg(7) 成为安装二进制包的入口——包管理由附属机制变为日常入口，以官方注记在案。", "EV-SUP-005578"),
    ("CL-RM-499607", "自旧版升级须先运行 pkg2ng 转换旧包数据库为新格式（r257444）——转换步骤本身成为 10.0 升级流程的一环。", "EV-SUP-005579"),
    ("CL-RM-499608", "bhyve(8) 随 FreeBSD 10.0 提供，要求 Intel VT-x 与 EPT，Nehalem 及以后支持而低端 Atom 不支持（r245652）——宿主虚拟化的准入线以官方注记在案。", "EV-SUP-005580"),
    ("CL-RM-499609", "10.0 加入 virtio(4) 支持，其接口源自 Linux KVM 的半虚拟化方案；BSD 许可净室实现覆盖磁盘、网络、内存气球与 PCI（r227652）。", "EV-SUP-005581"),
    ("CL-RM-499610", "BIND 移出基本系统，导入 NLnet Labs 维护的 unbound(8) 承担本地 DNS 解析与 DNSSEC——解析件换装以官方注记在案。", "EV-SUP-005582"),
    ("CL-RM-499611", "随 BIND 移出，nslookup 与 dig 不再属基本系统；注记要求改用 host(1)／drill(1)，或安装 dns/bind-tools（r255949）。", "EV-SUP-005583"),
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

P1031 = [
    "10.0 的包管理变化不是“新增一个工具”，而是“旧入口一起关掉”。发行注记把六个工具并列点名：pkg_add、pkg_create、pkg_delete、pkg_info、pkg_updating、pkg_version——它们被一并移除，pkg(7) 成为安装二进制包的入口。并列点名的写法说明这不是渐进弃用，而是集体退场。",
    "这六个工具覆盖了旧包管理的完整生命周期：安装、创建、删除、查询、更新、版本检查。把它们同时移除，意味着 10.0 之后基本系统里不再有“零散工具拼起来的包管理”，只剩一个统一入口。对用户而言，变化不在功能有无，而在操作路径被收束到一条。",
    "pkg(7) 的身份值得说明。注记称其为“next generation FreeBSD package manager”，并给出别称 pkgng。这个别称在社区里比正式名更常用，注记把它写进正文，等于承认了俗称的合法性；本节引用时保留原样，不把 pkgng 改写成“新版包管理器”之类的意译。",
    "升级路径是这次变化的另一半。注记明确要求：自旧版升级者须先运行 pkg2ng，把旧包数据库转换为新格式（r257444）。这一句把“换工具”变成“换数据格式”——工具可以重装，数据库必须迁移；迁移步骤因此被写进发行注记，而不是留给用户自己摸索。",
    "从制度角度看，包管理由“附属机制”变为“日常系统入口”，关键不在工具数量，而在默认路径。10.0 之后，安装软件的标准动作是 pkg install，而不是 ports 里 make install；源码构建退为可选路径。这一转向与 10.3.2 所述的 Ports 衔接互为表里。",
    "命名与记忆也是制度的一部分。注记同时给出正式名 pkg(7) 与俗称 pkgng，说明两者在 10.0 时点并存；后来的文献多用 pkg，但研究 2014 年前后的事，必须知道 pkgng 指的就是它。本节因此两名并列，不以后来的习惯改写当年的称法。",
    "把六个工具并列还有一个技术后果：它们的命令行接口互不相同，脚本与文档里长期混用。一次性移除，等于宣布这些接口不再受基本系统维护；依赖它们的自动化脚本必须改写成 pkg 子命令，或自行安装旧工具（若 Ports 仍提供）。发行注记不列迁移指南，只给结论，这一空白正是 10.3.2 要处理的衔接问题。",
    "pkg 作为“入口”还有一层含义：它把仓库、元数据与安装动作收进同一个命令，而不是像旧工具那样按动作分件。注记用 “install binary packages” 描述其职责，限定在“二进制包”上——源码构建仍归 Ports，两者分工在 10.0 时点已经清楚。",
    "从版本史看，10.0 不是 pkg 的起点，而是它成为默认入口的时点。注记的语气是“必须现在使用”，而非“首次引入”；这说明在此前的 9.x 系列里 pkg 已作为可选存在，10.0 做的是把可选变成唯一。这一区分对理解“转向”的性质很关键：不是从无到有，而是从并行到收束。",
    "对用户而言，最直接的变化是命令名。pkg_add 变成 pkg add，pkg_info 变成 pkg info——动词从后缀挪到子命令，参数风格也随之改变。注记没有逐一对照旧新命令，本节也不代它列对照表；可确认的只有一点：旧命令在 10.0 基本系统中已不存在。",
    "以上三条均有引文对应，本节不再补述。",
    "还有一点须记：pkg 的仓库地址、签名与元数据格式，注记均未展开，本节不越界补述。",
    "本节因此把“二进制转向”定义为三件事：旧工具移除、pkg 成为唯一入口、旧数据库须经 pkg2ng 转换。三件事各有引文支撑，合起来才构成“转向”的完整含义；只引其中一条，都会把制度变化写成工具更新。",
    "限度：本节所据为发行注记，属 L3；pkg(7) 的具体子命令、仓库签名与元数据格式，须回核 pkg 的官方文档与 10.0 的 handbook 章节。注记只记“换了入口”，不展开用法细节，本节也不代它展开。",
]

P1041 = [
    "bhyve 进入基本系统是 10.0 最具结构性的变化之一：它把“FreeBSD 作为虚拟机宿主”从第三方方案变成系统自带能力。发行注记的表述简短：BSD Hypervisor，bhyve(8) is included with FreeBSD。一句话把 bhyve 的身份定为基本系统组件，而非 Ports 里的可选包。",
    "准入线写得很具体：bhyve 需要 Intel CPU 的 VT-x 与 Extended Page Table（EPT）支持；这些特性在 Nehalem 及之后的型号上有，低端 Atom 没有。把 CPU 型号写进注记，等于把“能不能用”从软件问题变成硬件清单问题——用户先查 CPU，再谈配置。",
    "virtio 的加入是配套的一步。注记说明 virtio(4) 是为 Linux KVM 开发的半虚拟化接口，后来被其他虚拟机监视器采用（Xen 是显著例外）；FreeBSD 带来的是 BSD 许可的净室实现，覆盖磁盘 IO（virtio_blk、virtio_scsi）、网络 IO（vtnet）、内存气球（virtio_balloon）与 PCI。",
    "“净室实现”四个字值得停一下。它意味着代码不是从 Linux 移植，而是按接口规范重写；许可因此可以是 BSD，而不必继承 GPL。这与 10.1 的编译器替换是同一条思路：功能要对齐，许可要自主。注记把 virtio 条目单列，正因为它同时涉及接口兼容与许可清洁两个面向。",
    "测试范围也写进了注记：Qemu/KVM、VirtualBox 与 bhyve 上测过。这句话的信息量在于它承认互操作性——FreeBSD 的 virtio 驱动不只在自家 hypervisor 上验证，也在别家的实现上跑过。对宿主角色而言，这是必要的一步：客户机可能来自任何平台。",
    "宿主角色改变的是系统的默认运行假设：此前 FreeBSD 主要作为服务器或工作站直接跑应用，此后它还要作为平台去承载别的系统。这一角色变化不靠一句宣言，而靠准入线、驱动与测试范围三项具体安排落地，注记正好把三项都写了出来。",
    "CPU 清单的写法值得注意。注记没有说“支持大多数现代 CPU”，而是点名 Nehalem 及以后、并特别排除低端 Atom。这种写法把兼容性判断交给型号，而不是交给代际；对采购与部署而言，型号清单比“第几代”更好核。",
    "EPT 被单独点名，说明它不是一个可选加速项，而是 bhyve 运行的先决条件。VT-x 提供虚拟化扩展，EPT 提供二级地址转换；缺后者，内存虚拟化的开销会大到不可用。注记把两者并列，等于告诉用户：只查 VT-x 不够。",
    "virtio 的净室实现还有工程组织上的含义。净室意味着实现者不读 GPL 源码，只按公开规范写；这需要额外的规范梳理与测试成本，但换来许可上的自由。FreeBSD 选择这条路，而不是直接移植 Linux 驱动，与 10.1 换编译器的取向一致：能对齐接口，就不继承许可。",
    "覆盖面上，注记列了磁盘、网络、内存气球与 PCI 四类。这四类正好是客户机运行所需的最小集合：没有磁盘与网络，客户机无法工作；没有内存气球，宿主无法回收；没有 PCI，设备直通与枚举无从谈起。清单短，但闭合。",
    "测试于 Qemu/KVM、VirtualBox 与 bhyve 三处，说明实现按“跨 hypervisor 可用”设计。这一取向与 virtio 的初衷一致：它是为跨平台半虚拟化而生的接口，而非某家 hypervisor 的私有协议。FreeBSD 的实现遵循这一前提，才谈得上互操作。",
    "把 bhyve 与 virtio 并读，可见 10.0 的宿主能力是两件事的组合：hypervisor 本体进入基本系统，客户机驱动也跟着进来。只有前者，FreeBSD 只能跑自家客户机；两者齐备，才谈得上承载异构客户机。注记把两条相邻排列，正提示这一配套关系。",
    "与 10.4.2／10.4.3 的分工：本节处理“准入线”（CPU 特性与 virtio 配套），10.4.2 处理资源分配与隔离，10.4.3 处理虚拟化与容器的分工。三节共用同一份注记，但取句不同，本节只取 bhyve 与 virtio 两段。",
    "限度：本节所据为发行注记，属 L3；bhyve 的实际可用功能（如是否支持某代 CPU 的嵌套虚拟化）随版本演进，须回核各版本的 release notes 与手册。本节只记 10.0 时点的准入线，不把当时的限制当作永久结论。",
]

P1051 = [
    "BIND 移出基本系统，是 10.0 服务组件换装中最醒目的一条。发行注记写得干脆：BIND has been removed from the base system；取而代之的是 unbound(8)，由 NLnet Labs 维护，用于支持带 DNSSEC 的本地 DNS 解析。一句话里包含三个信息：移出什么、换成什么、谁维护。",
    "“不是替代品”这句限定同样重要。注记特别说明 unbound 不是 BIND 的 replacement，最新版 BIND 仍在 Ports 里。这一句防止读者把“移出基本系统”误读为“项目放弃 BIND”——BIND 只是从基本系统搬到 Ports，角色由系统组件变为可选软件。",
    "维护者的变化是许可与治理层面的线索。BIND 由 ISC 维护，unbound 由 NLnet Labs 维护；两者都是外部组织，但许可与代码基不同。FreeBSD 选择后者承担基本系统的解析职责，等于把这一块的维护依赖换了一个上游。注记只记事实，评价留待 10.8 节。",
    "连带影响落在用户习惯上。注记明确：nslookup 与 dig 不再属基本系统，用户应改用 host(1) 与 drill(1)；若仍要用原命令，可安装 dns/bind-tools。这一段把“换组件”具体化为“换命令”，是 10.x 替换潮中最容易被用户直接感知的一处。",
    "为什么解析件要专门化？BIND 是全能型 DNS 服务器，基本系统只需要“本地解析”这一小块功能；unbound 的定位更窄，正好覆盖这一块。注记用“support local DNS resolution functionality”描述其职责，措辞克制——它不承诺 unbound 能替代 BIND 的全部用途。",
    "把这件事放回 10.x 的整体图景：编译器换 clang、包管理换 pkg、hypervisor 进基本系统、解析件换 unbound——四条线共同指向同一个方向：基本系统变小、变纯、变专用，历史实现要么被替换，要么移入 Ports。BIND 的移出是这条线上的一个节点，而非孤立事件。",
    "BIND 的身份需要交代。它由 ISC 维护，长期是互联网 DNS 的事实标准实现，也是 FreeBSD 基本系统多年的解析件。把这样一个“标准件”移出，不是因为它不好用，而是因为基本系统只需要其中一小块功能；这一点从注记的措辞可以看出——它谈的是“本地解析”，不是“域名服务”。",
    "unbound 的定位与之匹配。它由 NLnet Labs 维护，主打验证型递归解析，DNSSEC 是其核心能力而非附加项。注记说导入它是“to support local DNS resolution functionality with DNSSEC”，把 DNSSEC 写在功能名里，说明验证能力是选型的理由之一。",
    "“不是替代品”的限定还牵涉支持边界。BIND 可以作权威服务器、转发器、缓存服务器；unbound 主要作递归与验证。基本系统只需要后者，所以注记敢于把前者移出而不担心功能缺口——需要权威服务的用户自会去装 BIND 或 NSD。",
    "命令层面的连带最容易被低估。nslookup 与 dig 是几代网管的学习入口，把它们移出基本系统，等于改变“新装机器上能直接用什么”。注记给出两条路：改用 host／drill，或装 dns/bind-tools。前者是替代，后者是保留旧习，注记把选择权交给用户。",
    "从治理角度看，这是一次“上游更换”。基本系统的解析件从 ISC 的 BIND 换成 NLnet Labs 的 unbound，维护依赖随之转移；两个上游的发布节奏、许可与缺陷响应方式都不同。注记不评价优劣，只记更换事实，评价留给 10.8 的许可分析。",
    "本节止于换装事实与连带影响，评价留给 10.8。",
    "专门化是这条变化的底色。10.5 整节讲“以更专门化的组件替换历史实现”，BIND→unbound 是最典型的一例：用窄而深的组件，替换宽而全的历史实现。窄化降低了基本系统需要维护的面，代价是用户若需要宽功能，须自行加装。",
    "与 10.5.2／10.5.3 的分工：本节记 BIND→unbound 的换装事实，10.5.2 处理服务组件专门化的一般趋势，10.5.3 处理替换的兼容要求（如命令改名）。三节共用同一段注记，本节只取移出与命令两条。",
    "限度：本节所据为发行注记，属 L3；unbound 在 10.0 中的默认配置、DNSSEC 验证的默认开关，须回核 handbook 与 rc.conf 文档。注记只记“导入了什么”，不保证“默认启用什么”，本节不作此推断。",
]

BASE = "05-卷册大纲/第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）/第10章-FreeBSD 10.x：基本系统开始脱离传统 Unix 工具链（2014–2016）/"
files = {
    BASE + "10.3-软件包管理由附属机制变为日常系统入口/10.3.1-软件安装路径的二进制转向.md": (
        fm("10.3.1", "10.3", "pkgng 成为日常入口，软件安装由编译转向二进制获取。",
           "2026-12-09 g6-b015 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.3.1 软件安装路径的二进制转向\n\n" + "\n\n".join(P1031) + "\n\n"
        + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
        + block(b1, "CL-RM-499606", "10.0-RELEASE 注记记：pkg_add 等六个旧包工具移除，pkg(7) 成为安装二进制包入口。") + "\n"
        + block(b2, "CL-RM-499607", "注记记：自旧版升级须先跑 pkg2ng 转换包数据库（r257444）。") + "\n"),
    BASE + "10.4-虚拟机宿主能力改变 FreeBSD 的运行角色/10.4.1-宿主虚拟化的准入线.md": (
        fm("10.4.1", "10.4", "bhyve 随 10.0 进入基本系统，宿主能力成为系统职能。",
           "2026-12-09 g6-b015 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.4.1 宿主虚拟化的准入线\n\n" + "\n\n".join(P1041) + "\n\n"
        + qlines(q3) + "\n\n" + qlines(q4) + "\n\n"
        + block(b3, "CL-RM-499608", "注记记：bhyve(8) 随 FreeBSD 提供，需 VT-x 与 EPT，Nehalem 及以后支持（r245652）。") + "\n"
        + block(b4, "CL-RM-499609", "注记记：virtio(4) 支持加入，含磁盘／网络／内存气球／PCI 的 BSD 许可净室实现（r227652）。") + "\n"),
    BASE + "10.5-基本系统服务开始以更专门化的组件替换历史实现/10.5.1-域名解析件的换装.md": (
        fm("10.5.1", "10.5", "BIND 移出基本系统，解析件改以 LDNS 与 Unbound 承担。",
           "2026-12-09 g6-b015 以 FreeBSD 10.0-RELEASE 官方发行注记（ref 4091，L3）填充")
        + "# 10.5.1 域名解析件的换装\n\n" + "\n\n".join(P1051) + "\n\n"
        + qlines(q5) + "\n\n" + qlines(q6) + "\n\n"
        + block(b5, "CL-RM-499610", "注记记：BIND 移出基本系统，导入 NLnet Labs 的 unbound(8) 提供本地解析与 DNSSEC。") + "\n"
        + block(b6, "CL-RM-499611", "注记记：nslookup／dig 离开基本系统，改用 host／drill 或装 dns/bind-tools（r255949）。") + "\n"),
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