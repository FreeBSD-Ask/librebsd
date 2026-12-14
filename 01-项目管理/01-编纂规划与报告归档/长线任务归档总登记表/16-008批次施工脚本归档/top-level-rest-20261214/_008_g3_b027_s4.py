# -*- coding: utf-8 -*-
"""008-3 V64 b027 S4：core 页五节＋提交指南两节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第3章-NetBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_CORE = ("THE NETBSD FOUNDATION. NetBSD Core Group[EB/OL]. [2026-12-12]. "
            "https://www.netbsd.org/people/core.html.")
BIB_GUIDE = ("THE NETBSD FOUNDATION. NetBSD Commit Guidelines[EB/OL]. [2026-12-12]. "
             "https://www.netbsd.org/developers/commit-guidelines.html.")

JOBS = [
    ("V64.3.2.5", "3.2-1993–1995 年核心开发者与项目管理", "3.2.5-方向设定的集体口吻.md",
     "ref11591#url", BIB_CORE, "CL-RM-500156",
     "方向设定的集体口吻：核心的职能是设定整个项目的方向与目标、推广兴趣并审议架构问题。口吻是集体的，不是个人裁断——官方页以复数主语写核心的职能。"),
    ("V64.3.3.2", "3.3-核心团队的形成", "3.3.2-架构问题的审议职能.md",
     "ref11591#url", BIB_CORE, "CL-RM-500157",
     "架构问题的审议职能：严重架构问题须经核心审议，这构成技术把关的正式环节。审议的对象是系统的可行性——核心的架构权以审议而非命令的方式行使。"),
    ("V64.3.11.2", "3.11-核心团队的长期演变", "3.11.2-历任核心名单的跨度.md",
     "ref11591#url", BIB_CORE, "CL-RM-500158",
     "历任核心名单的跨度：历任名单列约二十人，涵盖创始一代（Demetriou、de Raadt、Glass、Hannum）与后续接任者。二十余人跨越三十余年，名册即一部人事简史。"),
    ("V64.3.11.3", "3.11-核心团队的长期演变", "3.11.3-创始成员的名册去向.md",
     "ref11591#url", BIB_CORE, "CL-RM-500159",
     "创始成员的名册去向：创始四人皆列于历任名录，现任七人与创始一代无重叠。名册的分层记录了世代更替的完整轨迹——创始与现任由同一页面相续。"),
    ("V64.3.11.4", "3.11-核心团队的长期演变", "3.11.4-现任席位的名单相续.md",
     "ref11591#url", BIB_CORE, "CL-RM-500160",
     "现任席位的名单相续：现任名单与历任名单并列同页，人员可逐年比对。同页并置使席位的相续关系一目了然，更替不必依赖会议记录。"),
    ("V64.3.4.4", "3.4-核心团队的技术管理职能", "3.4.4-生成式代码的准入禁令.md",
     "ref11509#3", BIB_GUIDE, "CL-RM-500161",
     "生成式代码的准入禁令：大语言模型产出的代码被视为污染代码，须核心书面许可方可提交。生成式工具被整体归入污染代码一类——禁令的宽严以工具清单的罗列为界。"),
    ("V64.3.7.3", "3.7-提交者与代码提交权", "3.7.3-未经自审的代码禁令.md",
     "ref11509#2", BIB_GUIDE, "CL-RM-500162",
     "未经自审的代码禁令：非自写代码须核许可、核作者、核无抄袭，三道并查。外来代码的准入以三查为门槛——许可、作者唯一性与无抄袭缺一不可。"),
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
               "2026-12-12 V64 补证批 b027）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        rid = "11591" if "ref11591" in anchor else "11509"
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b027\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b027，DOC_MINE，NetBSD 官方页复用）\n")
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