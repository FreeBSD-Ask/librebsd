# -*- coding: utf-8 -*-
"""008-3 V64 b028 S4：提交指南四节＋基金会／委员会三节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第3章-NetBSD 项目治理"
BASE9 = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第9章-DragonFly BSD 个人领导结构"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_GUIDE = ("THE NETBSD FOUNDATION. NetBSD Commit Guidelines[EB/OL]. [2026-12-12]. "
             "https://www.netbsd.org/developers/commit-guidelines.html.")
BIB_FO = ("THE NETBSD FOUNDATION. The NetBSD Foundation, Inc.[EB/OL]. [2026-12-12]. "
          "https://www.netbsd.org/foundation/.")
BIB_CO = ("THE NETBSD FOUNDATION. Executive Committees of The NetBSD Foundation[EB/OL]. "
          "[2026-12-12]. https://www.netbsd.org/foundation/executive-committees.html.")

JOBS = [
    ("V64.3.7.1", "3.7-提交者与代码提交权", "3.7.1-提交权的技术边界.md",
     "ref11509#url", BIB_GUIDE, "CL-RM-500164",
     "提交权的技术边界：提交者只提交自己熟悉的代码；越出熟悉范围须先请该领域开发者评审，新人须先找保荐人。提交权以熟悉度为界，以保荐人为入口。"),
    ("V64.3.4.5", "3.4-核心团队的技术管理职能", "3.4.5-明显修补的免审界线.md",
     "ref11509#url", BIB_GUIDE, "CL-RM-500165",
     "明显修补的免审界线：显然不会引起异议的修补可免讨论与复审——定义直接借用 GCC 的措辞。免审以「无人可异议」为限，界线极窄。"),
    ("V64.3.10.1", "3.10-技术自治与项目整体管理", "3.10.1-侵入度与审批层级.md",
     "ref11509#url", BIB_GUIDE, "CL-RM-500166",
     "侵入度与审批层级：改动侵入度越高，所需前置批准层级越高。分级门槛与侵入度直接挂钩，形成阶梯式的许可结构。"),
    ("V64.3.4.1", "3.4-核心团队的技术管理职能", "3.4.1-重大改动的预先核准.md",
     "ref11509#url", BIB_GUIDE, "CL-RM-500167",
     "重大改动的预先核准：实现重要新功能须先在适当的技术邮件列表先行讨论。讨论是批准的前置，异步列表是制度要求的议事场。"),
    ("V64.3.4.2", "3.4-核心团队的技术管理职能", "3.4.2-整包新增的准入程序.md",
     "ref11509#url", BIB_GUIDE, "CL-RM-500168",
     "整包新增的准入程序：新增整包（如 openldap）须先在列表讨论并经核心批准。双重门槛——列表讨论加核心批准，比普通修补多一层。"),
    ("V64.3.10.4", "3.10-技术自治与项目整体管理", "3.10.4-外部代码的许可审查.md",
     "ref11509#2", BIB_GUIDE, "CL-RM-500169",
     "外部代码的许可审查：引入外来代码须先核许可可并入、可自由分发，并核作者唯一性与无抄袭。三道并查是引入外部代码的准入条件。"),
    ("V64.3.12.2", "3.12-NetBSD 治理结构的分工形态", "3.12.2-开发者大会的选举权.md",
     "ref11595#url", BIB_FO, "CL-RM-500170",
     "开发者大会的选举权：理事会成员由开发者社区选举产生，依循选举程序。权力自下而上，法人理事的合法性来自开发者群体。"),
    ("V64.3.12.3", "3.12-NetBSD 治理结构的分工形态", "3.12.3-执行委员会的制度位置.md",
     "ref11596#url", BIB_CO, "CL-RM-500171",
     "执行委员会的制度位置：执行委员会依章程 5.9 于 2003 年 1 月 14 日成立并修订，其后按议题分批设立。委员会是依章程条款派生的机构。"),
    ("V64.3.9.5", "3.9-项目委员会与局部管理", "3.9.5-委员会与核心的分界.md",
     "ref11596#url", BIB_CO, "CL-RM-500172",
     "委员会与核心的分界：核心委员会的职能是为 Foundation 核心开源软件产品建立技术指导。其对象是 Foundation 的软件资产，与项目核心的技术职能分轨。"),
]


def main() -> int:
    for sub, d, fn, anchor, bib, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V64 补证批 b028）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        rid = "11509" if "ref11509" in anchor else ("11595" if "ref11595" in anchor else "11596")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b028\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b028，DOC_MINE，NetBSD 官方页复用）\n")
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