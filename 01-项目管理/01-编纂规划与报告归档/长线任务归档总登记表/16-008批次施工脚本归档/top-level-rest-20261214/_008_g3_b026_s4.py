# -*- coding: utf-8 -*-
"""008-3 V64 b026 S4：NetBSD 十节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第3章-NetBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_HIST = ("THE NETBSD FOUNDATION. History of the NetBSD Project[EB/OL]. [2026-12-12]. "
            "https://www.netbsd.org/about/history.html.")
BIB_CORE = ("THE NETBSD FOUNDATION. NetBSD Core Group[EB/OL]. [2026-12-12]. "
            "https://www.netbsd.org/people/core.html.")
BIB_APP = ("THE NETBSD FOUNDATION. New NetBSD developer application procedure[EB/OL]. "
           "[2026-12-12]. https://www.netbsd.org/foundation/policies/application-procedure.html.")

JOBS = [
    ("V64.3.1.1", "3.1-1993 年 NetBSD 项目的形成", "3.1.1-四位创始人的署名.md",
     "11590", BIB_HIST, "CL-RM-500139",
     "四位创始人署名：官方史页把创立记在 Demetriou、de Raadt、Glass 与 Hannum 四人名下，未提提案人。创始人名单以官方史页为准，提案人一说不在此列。"),
    ("V64.3.1.2", "3.1-1993 年 NetBSD 项目的形成", "3.1.2-补丁质量不满的由来.md",
     "11590", BIB_HIST, "CL-RM-500140",
     "补丁质量不满的由来：对散落补丁质量的不满、既无法把补丁并入 386BSD，直接催生了 1993 年 NetBSD 的创立。制度动因起于补丁渠道的堵塞，而非单纯的技术路线之争。"),
    ("V64.3.1.3", "3.1-1993 年 NetBSD 项目的形成", "3.1.3-架构独立的首要取向.md",
     "11590", BIB_HIST, "CL-RM-500141",
     "架构独立的首要取向：NetBSD 的初始焦点是质量与架构独立，FreeBSD 其后成立并聚焦 i386 PC 平台。两项目的取向差异由官方史页明写，分叉的技术取向从一开始就不同。"),
    ("V64.3.1.4", "3.1-1993 年 NetBSD 项目的形成", "3.1.4-网名所记的技术起点.md",
     "11590", BIB_HIST, "CL-RM-500142",
     "技术起点：NetBSD 根植于 UCB 4.3BSD，经 Net/2 发行与 386BSD 而下。三段谱系并陈，技术来源不由单一渠道——网名所记的互联网取向，与技术谱系的互联网分发环节相合。"),
    ("V64.3.3.1", "3.3-核心团队的形成", "3.3.1-技术管理层的自我定位.md",
     "11591", BIB_CORE, "CL-RM-500143",
     "技术管理层的自我定位：官方页自比大公司的技术管理层。职责限于技术面，不涉法人事务——定位由项目自己的页面写定。"),
    ("V64.3.3.5", "3.3-核心团队的形成", "3.3.5-非冗余的自我辩解.md",
     "11591", BIB_CORE, "CL-RM-500144",
     "非冗余的自我辩解：官方页特意否认核心属 dead weight，并列三项职能——设定方向与目标、推广兴趣、审议架构问题。辩解本身反映外界质疑的存在，官方页以职能清单作答。"),
    ("V64.3.11.1", "3.11-核心团队的长期演变", "3.11.1-现任核心的七人构成.md",
     "11591", BIB_CORE, "CL-RM-500145",
     "现任核心的七人构成：现任核心为七人——Zoulas、Silvers、Husemann、Green、Okuyama、Elz、Campbell。名单与邮箱公开可查，席位规模定为七。"),
    ("V64.3.5.1", "3.5-开发者成员制度", "3.5.1-引荐入会的申请路径.md",
     "11592", BIB_APP, "CL-RM-500146",
     "引荐入会的申请路径：入会以现有会员愿意担保为前提。申请人可请人担保，但发起方须是会员——制度上不设自荐入口，程序页的表述把动议权留给在会者。"),
    ("V64.3.5.3", "3.5-开发者成员制度", "3.5.3-会员评议期的成文.md",
     "11592", BIB_APP, "CL-RM-500147",
     "会员评议期的成文：申请公示十四天征集意见。评议期以日历日计，成文于程序页——异议有固定的表达窗口，入会程序据此可预期。"),
    ("V64.3.5.5", "3.5-开发者成员制度", "3.5.5-协议与账号的先后次序.md",
     "11592", BIB_APP, "CL-RM-500148",
     "协议与账号的先后次序：先签会员协议、后由会员委员会请管理员开账号。文书在前、账号在后，次序在程序页上写定——账号的开通以协议回签为前置。"),
]


def main() -> int:
    for sub, d, fn, rid, bib, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref{rid}#url -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V64 补证批 b026）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b026\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b026，DOC_MINE，NetBSD 官方页）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", f"ref:{rid}", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())