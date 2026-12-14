# -*- coding: utf-8 -*-
"""008-3 V64 b037 S4：OpenBSD goals／mail 十节落树（ch5）。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第5章-OpenBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_G = ("THE OPENBSD PROJECT. OpenBSD Project Goals[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/goals.html.")
BIB_M = ("THE OPENBSD PROJECT. Mailing Lists[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/mail.html.")

JOBS = [
    ("V64.5.1.3", "5.1-1995 年分叉后的项目形成", "5.1.3-选址动因的成文缺环.md", "ref10802#url",
     "10802", BIB_G, "CL-RM-500280",
     "选址动因的成文缺环：目标页只以结论句写定项目在加拿大开发发行、依加拿大法律可出口加密，选择加拿大的决策过程与其时考量并无成文记录。可证的只有结论，动因链条仍缺环。"),
    ("V64.5.3.4", "5.3-提交者权限与代码进入主线", "5.3.4-许可白名单与 NDA 的排除.md",
     "ref10802#url", "10802", BIB_G, "CL-RM-500281",
     "许可白名单与 NDA 的排除：只并入许可可接受者，ISC 与伯克利式优先，新代码不接受 GPL，NDA 一律拒绝。许可政策写成三档白名单，排除项与优先项同条写定。"),
    ("V64.5.4.2", "5.4-子系统维护与责任分工", "5.4.2-移植范围的维护负担.md", "ref10802#url",
     "10802", BIB_G, "CL-RM-500282",
     "移植范围的维护负担：目标页写明支持尽可能多的系统与硬件。支持面即维护面，负担由目标条款预设，移植扩张与人力约束同源。"),
    ("V64.5.4.4", "5.4-子系统维护与责任分工", "5.4.4-列表数量的有意节制.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500283",
     "列表数量的有意节制：列表数量被有意限制，以减少交叉投递并使信息面向广域读者。节制列表不是资源不足的将就，而是分发效率的设计。"),
    ("V64.5.5.3", "5.5-项目领导与子系统责任制", "5.5.3-开发者导向的项目宗旨.md",
     "ref10802#url", "10802", BIB_G, "CL-RM-500284",
     "开发者导向的项目宗旨：项目以开发者为取向，包括举办仅限开发者的黑客松。开发者导向写成目标条款，黑客松是其制度体现。"),
    ("V64.5.5.4", "5.5-项目领导与子系统责任制", "5.5.4-开发者目标的自陈差异.md",
     "ref10802#url", "10802", BIB_G, "CL-RM-500285",
     "开发者目标的自陈差异：各开发者目标与优先级并不相同，只有共享目标可被归类。项目不把统一目标强加于个人，共同目标只是交集。"),
    ("V64.5.7.1", "5.7-邮件列表与异步协作", "5.7.1-唯一受审核的列表.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500286",
     "唯一受审核的列表：除公告列表外，各列表不设审核。发言成本极低，审核只留给公告渠道，讨论面与公告面按审核与否分治。"),
    ("V64.5.9.1", "5.9-技术项目与开发者自治", "5.9.1-技术优先于政治的取向.md", "ref10802#url",
     "10802", BIB_G, "CL-RM-500287",
     "技术优先于政治的取向：项目尽量去政治化，解决方案依技术优点定案。技术裁决的判据是技术优点而非政治立场。"),
    ("V64.5.10.3", "5.10-技术决策的议事与记录", "5.10.3-发行节律的六月周期.md", "ref10802#url",
     "10802", BIB_G, "CL-RM-500288",
     "发行节律的六月周期：目标页写明发行约每六个月一次。六月周期是成文目标，发行节律由此可期，而非事后追认的惯例。"),
    ("V64.5.10.4", "5.10-技术决策的议事与记录", "5.10.4-安全响应的优先次序.md", "ref10802#url",
     "10802", BIB_G, "CL-RM-500289",
     "安全响应的优先次序：注意安全问题并抢在他人之前修复，力争成为最安全操作系统。安全响应被写成首要目标之一，抢修次序先于其余议题。"),
]


def main() -> int:
    for sub, d, fn, anchor, rid, bib, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b037）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b037\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b037，DOC_MINE，openbsd.org 官站复用）\n")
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