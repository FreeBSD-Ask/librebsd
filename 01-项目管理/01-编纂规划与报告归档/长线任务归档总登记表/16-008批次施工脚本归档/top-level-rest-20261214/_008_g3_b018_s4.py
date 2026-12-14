# -*- coding: utf-8 -*-
"""008-3 V16 b018 S4：glibc / binutils 官方页六节落树（ref11568/11569，D2）。"""
import io

BASE = ("05-卷册大纲/第16卷-GNU 与自由软件运动（1970–2026）/第3章-GNU 系统的构造与长期开发")
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_GLIBC = "GNU C LIBRARY PROJECT. The GNU C Library[EB/OL]. [2026-12-12]. https://sourceware.org/glibc/."
BIB_BINU = "GNU BINUTILS PROJECT. GNU Binutils[EB/OL]. [2026-12-12]. https://sourceware.org/binutils/."

JOBS = [
    # (subsection, dir, filename, ref, bib, claim, summary)
    ("V16.3.2.1", "3.2-GNU C Library", "3.2.1-C 函数库的项目地位.md", "11568", BIB_GLIBC,
     "CL-RM-500068",
     "glibc 官方页自述：项目为 GNU 系统与 GNU/Linux 系统提供核心库，服务范围亦及于以 Linux 为内核的许多其他系统。基座地位由此确立——它不是某一个发行版的组件，而是整个 GNU 用户空间与内核之间的接口层。"),
    ("V16.3.2.2", "3.2-GNU C Library", "3.2.2-函数库的起步年份.md", "11568", BIB_GLIBC,
     "CL-RM-500069",
     "起步年份以官方口径为准：项目始于 1988 年前后（circa 1988）。到官方页自述时，项目已逾三十年——这一表述同时把它定位在 GNU 计划宣布后数年、内核仍处 Hurd 构想期的时点上。"),
    ("V16.3.2.3", "3.2-GNU C Library", "3.2.3-核心库的接口覆盖.md", "11568", BIB_GLIBC,
     "CL-RM-500070",
     "接口覆盖面是兼容性的保证：glibc 提供 ISO C11、POSIX.1-2008、BSD 与操作系统特定 API 等关键接口，并遵循包括 IEEE 754-2008 在内的相关标准。标准与方言并置，使同一库同时承载标准化与历史兼容两条要求。"),
    ("V16.3.2.6", "3.2-GNU C Library", "3.2.6-库叙述的官方出处.md", "11568", BIB_GLIBC,
     "CL-RM-500071",
     "库史叙述的出处层级：起步年份与年岁取项目官方页自述，完整发行史以项目 wiki 的发行史页为档案。官方文档作 L3 级依据，与全卷对官方材料的出处口径一致；具体版本细节仍应回核发行公告。"),
    ("V16.3.3.1", "3.3-binutils 与基础开发工具", "3.3.1-基础二进制工具的成套供给.md", "11569", BIB_BINU,
     "CL-RM-500072",
     "成套供给的范围：GNU Binutils 官方页自述为一套二进制工具集，主干是 ld 链接器、as 汇编器与 gold（仅 ELF 的新式更快链接器）。此外还含归档、符号表、目标文件处理等工具——工具链底层由此成套。"),
    ("V16.3.3.2", "3.3-binutils 与基础开发工具", "3.3.2-工具链的底层定位.md", "11569", BIB_BINU,
     "CL-RM-500073",
     "底层定位：binutils 多数程序经 BFD 库做低层二进制操作、经 opcodes 库汇编与反汇编机器指令；官方自述其存在的首要理由是让 GNU 系统具备编译和链接程序的能力。定位在最下端，意味着它服务于编译器与构建系统，而不直接面向应用。"),
]


def main() -> int:
    for sub, d, fn, ref, bib, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref{ref}#url -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V16 补证批 b018）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V16.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{ref}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V16-b018\tsupplemented"
            "\t联网查证：（2026-12-12 V16 补证批 b018，DOC_MINE D2，项目官方页）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V16.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", f"ref:{ref}", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
