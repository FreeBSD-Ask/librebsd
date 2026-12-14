# -*- coding: utf-8 -*-
"""008-3 V16 b019 S4：binutils 四节落树（ref11569 复用，D2）。"""
import io

BASE = "05-卷册大纲/第16卷-GNU 与自由软件运动（1970–2026）/第3章-GNU 系统的构造与长期开发/3.3-binutils 与基础开发工具"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = "GNU BINUTILS PROJECT. GNU Binutils[EB/OL]. [2026-12-12]. https://sourceware.org/binutils/."

JOBS = [
    ("V16.3.3.3", "3.3.3-成套供给的便利效应.md", "CL-RM-500078",
     "成套供给的便利效应由采用面印证：binutils 官方页自述工具已被移植到多数主流 UNIX 变体与 Wintel 系统，其存在的首要理由是让 GNU 系统具备编译和链接程序的能力。移植面越广，系统装配时自建底层工具的必要性越低——便利效应落在装配成本上。"),
    ("V16.3.3.4", "3.3.4-工具与编译器的配合.md", "CL-RM-500079",
     "工具与编译器的配合以库为接口：binutils 多数程序经 BFD 库做低层二进制操作、经 opcodes 库汇编与反汇编机器指令，最终服务于编译器产出的汇编与链接环节。分工由此固定——编译器生成汇编与目标文件，binutils 承接其下的机器指令层。"),
    ("V16.3.3.5", "3.3.5-底层工具的维护节奏.md", "CL-RM-500080",
     "维护节奏以分支与 tag 制度稳定下来：发行自分支切出（binutils-M_NN-branch），发行后分支仍持续接收提交，发行临近时有预发行 tarball 供预览，分支点与发行点各有 tag。版本表上的稳定节奏，背后是这套可追溯的仓库制度。"),
    ("V16.3.3.6", "3.3.6-成套叙述的发行注记.md", "CL-RM-500081",
     "成套化的叙述以发行注记为据：版本变更的细节分散于 binutils、gas、ld 三份 NEWS 文件，以组件为纲。叙述取舍与全卷一致——先取官方注记的组件划分，再回核各组件 NEWS 的变更条目。"),
]


def main() -> int:
    for sub, fn, cid, summary in JOBS:
        md = f"{BASE}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref11569#url -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V16 补证批 b019）\n\n"
               f"{summary}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V16.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t11569\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V16-b019\tsupplemented"
            "\t联网查证：（2026-12-12 V16 补证批 b019，DOC_MINE D2，binutils 官方页复用）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V16.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", "ref:11569", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
