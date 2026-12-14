# -*- coding: utf-8 -*-
"""008-3 V16 b020 S4：Emacs 1981 论文四节落树（ref5818 首用，D2）。"""
import io

BASE = "05-卷册大纲/第16卷-GNU 与自由软件运动（1970–2026）/第3章-GNU 系统的构造与长期开发/3.6-Emacs、Texinfo 与软件开发环境"
DISC = ("引文按 L4 纪律：以上为当事人一手记载，属过程性证据，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = ("STALLMAN R M. EMACS: The Extensible, Customizable Display Editor[EB/OL]. "
       "(1981)[2026-12-12]. https://www.gnu.org/software/emacs/emacs-paper.html.")

JOBS = [
    ("V16.3.6.3", "3.6.3-开发环境的自举能力.md", "CL-RM-500093",
     "自举能力由自文档承担：EMACS 的自文档以控制系统运行的同一批表与数据结构为据（命令分派表与已装载库），文档与实现同源。1981 年论文把「程序能回答关于自身如何使用的提问」列为可学习性的前提，自举由此成为工程独立的标志。"),
    ("V16.3.6.4", "3.6.4-配套工具对贡献门槛的降低.md", "CL-RM-500094",
     "配套降低贡献门槛的机制是库：新定义与重定义的函数可束为库，用户以库为单位发布共享扩展，使其实际成为基本系统的一部分。经由这条路径，许多人得以互不干扰地为系统开发做贡献——贡献的单位从整套系统下移到单个库。"),
    ("V16.3.6.5", "3.6.5-环境对贡献者的门槛.md", "CL-RM-500095",
     "门槛的另一面：EMACS 由许多独立函数模块化构成，用户以与原始系统相同的语言编写函数定义来扩展功能。模块化降低了互扰，但也要求贡献者掌握该系统语言——入门记录所评估的正是这份语言与环境的双重学习成本。"),
    ("V16.3.6.6", "3.6.6-配套叙述的发行文书.md", "CL-RM-500096",
     "发行文书固定了配套叙述的边界：1981 年论文自述 EMACS 按「共同分享」基础发行，一切改进须回交作者纳入发行。回交流程与发行面由当事人一手文书固定，此后的贡献条款叙述皆以此为准。"),
]


def main() -> int:
    for sub, fn, cid, summary in JOBS:
        md = f"{BASE}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref5818#url -->\n"
               f"**学术记载**（证据等级：L4，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V16 补证批 b020）\n\n"
               f"{summary}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V16.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t5818\t{cid}\tacademic_work\tprimary\tD2\tsupp-V16-b020\tsupplemented"
            "\t联网查证：（2026-12-12 V16 补证批 b020，DOC_MINE D2，Stallman 1981 论文）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V16.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", "ref:5818", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
