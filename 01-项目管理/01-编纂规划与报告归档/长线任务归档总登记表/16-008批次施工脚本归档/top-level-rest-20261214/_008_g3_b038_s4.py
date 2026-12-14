# -*- coding: utf-8 -*-
"""008-3 V64 b038 S4：OpenBSD anoncvs／mail／hackathons 十节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第5章-OpenBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_C = ("THE OPENBSD PROJECT. OpenBSD Anonymous CVS[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/anoncvs.html.")
BIB_M = ("THE OPENBSD PROJECT. Mailing Lists[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/mail.html.")
BIB_H = ("THE OPENBSD PROJECT. Hackathons[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/hackathons.html.")

JOBS = [
    ("V64.5.2.1", "5.2-CVS 时代的提交实践与共同体", "5.2.1-四个源码仓库的划分.md", "ref10805#url",
     "10805", BIB_C, "CL-RM-500291",
     "四个源码仓库的划分：官方 AnonCVS 页列 src、ports、www、xenocara 四个在役源码仓库。仓库分治是公开写定的结构，而非口头惯例。"),
    ("V64.5.2.2", "5.2-CVS 时代的提交实践与共同体", "5.2.2-读写两级的权限划分.md",
     "ref10805#url", "10805", BIB_C, "CL-RM-500292",
     "读写两级的权限划分：官方页写明源码树访问只有两级，开发者读写、其他人只读。权限阶梯仅两档，无中间层级。"),
    ("V64.5.2.3", "5.2-CVS 时代的提交实践与共同体", "5.2.3-中央仓库的合并机制.md",
     "ref10805#url", "10805", BIB_C, "CL-RM-500293",
     "中央仓库的合并机制：匿名 CVS 直连中央仓库，全套 CVS 命令可用，合并不成时保留未改动副本并给出带注解的改动。中央仓库是唯一汇合点。"),
    ("V64.5.3.5", "5.3-提交者权限与代码进入主线", "5.3.5-读取权限的公众面向.md",
     "ref10805#url", "10805", BIB_C, "CL-RM-500294",
     "读取权限的公众面向：整棵源码树可从匿名服务器下载，另备 tarball 预载以省时省带宽。读取面对公众无门槛。"),
    ("V64.5.7.2", "5.7-邮件列表与异步协作", "5.7.2-纯文本与七十二列宽.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500295",
     "纯文本与七十二列宽：邮件须纯文本、每行七十二字符，因许多读者用文本邮件程序，超宽行不可读。体例约束落在阅读端。"),
    ("V64.5.7.3", "5.7-邮件列表与异步协作", "5.7.3-主题行的基本规定.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500296",
     "主题行的基本规定：主题行须有意义，空主题会被退回列表管理并延迟送达。主题行被当作可操作的准入条件。"),
    ("V64.5.7.4", "5.7-邮件列表与异步协作", "5.7.4-提问前的自查准则.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500297",
     "提问前的自查准则：发问前须先读 INSTALL.*、FAQ 与相关人页并查列表存档。自查被写成发问的前置义务。"),
    ("V64.5.7.5", "5.7-邮件列表与异步协作", "5.7.5-附件类型的白名单.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500298",
     "附件类型的白名单：只允许补丁、shar、图像与小 tar／zip 等少量类型，其余须送审核。附件按白名单准入。"),
    ("V64.5.8.1", "5.8-黑客松与开发组织", "5.8.1-首次黑客松的地点.md", "ref10064#url",
     "10064", BIB_H, "CL-RM-500299",
     "首次黑客松的地点：1999 年 6 月首次黑客松在卡尔加里一所住宅举行。事件时间与地点由官方页写定。"),
    ("V64.5.8.4", "5.8-黑客松与开发组织", "5.8.4-黑客松邀请制的准入.md", "ref10064#url",
     "10064", BIB_H, "CL-RM-500300",
     "黑客松邀请制的准入：仅限受邀者参加，社区中显露潜力的新人有时受邀以试其能力。准入由邀请而非报名决定。"),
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
               "2026-12-13 V64 补证批 b038）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b038\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b038，DOC_MINE，openbsd.org 官站复用）\n")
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