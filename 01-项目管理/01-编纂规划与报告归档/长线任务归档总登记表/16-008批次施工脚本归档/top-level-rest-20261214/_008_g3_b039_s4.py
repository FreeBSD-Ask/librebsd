# -*- coding: utf-8 -*-
"""008-3 V64 b039 S4：十节落树（b039）。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第5章-OpenBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_H = ("THE OPENBSD PROJECT. Hackathons[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/hackathons.html.")
BIB_M = ("THE OPENBSD PROJECT. Mailing Lists[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/mail.html.")
BIB_P = ("THE OPENBSD PROJECT. OpenBSD -current Changelog[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/plus.html.")
BIB_I = ("THE OPENBSD PROJECT. OpenBSD[EB/OL]. [2026-12-13]. https://www.openbsd.org/.")

JOBS = [
    ("V64.5.8.2", "5.8-黑客松与开发组织", "5.8.2-名称拟造者的两说.md", "ref10064#url", "10064",
     BIB_H, "CL-RM-500303",
     "名称拟造者的两说：官方页自陈 hackathon 一词或由 Theo 或由 Niels Provos 拟造。拟造者只有两说并陈，无单一确证。"),
    ("V64.5.8.3", "5.8-黑客松与开发组织", "5.8.3-黑客松只写代码的会风.md", "ref10064#url", "10064",
     BIB_H, "CL-RM-500304",
     "黑客松只写代码的会风：不设演讲与日程，同室连时写代码，会议宗旨就是写代码。会议形式被压到只留协作本体。"),
    ("V64.5.8.5", "5.8-黑客松与开发组织", "5.8.5-会议经费的来源结构.md", "ref10064#url", "10064",
     BIB_H, "CL-RM-500305",
     "会议经费的来源结构：场地与住宿通常由对项目或基金会的捐款出资，多数开发者自付差旅。公费与自费按项分担。"),
    ("V64.5.11.5", "5.11-OpenBSD 治理结构的制度特征", "5.11.5-压低开支的自述原话.md",
     "ref10064#url", "10064", BIB_H, "CL-RM-500306",
     "压低开支的自述原话：场地向来择极为经济者，多在高校附近或物价较低处。省钱是明写的选址原则。"),
    ("V64.5.9.4", "5.9-技术项目与开发者自治", "5.9.4-重复提问的共同体成本.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500307",
     "重复提问的共同体成本：官方礼法点明不愿在同一月内第五次看到同一问题。重复提问被写成可感的共同体负担。"),
    ("V64.5.10.1", "5.10-技术决策的议事与记录", "5.10.1-列表存档的回溯能力.md", "ref10809#url",
     "10809", BIB_M, "CL-RM-500308",
     "列表存档的回溯能力：主要列表均设归档入口（以最活跃的 misc 为例），讨论可回溯。存档是列表面向的共同记忆。"),
    ("V64.5.10.2", "5.10-技术决策的议事与记录", "5.10.2-网页变更日志的公布.md", "ref10810#url",
     "10810", BIB_P, "CL-RM-500309",
     "网页变更日志的公布：变更日志页由人工选录，宣称涵盖一切重要且用户可见的改动。公布面按重要性与可见性裁剪。"),
    ("V64.5.10.5", "5.10-技术决策的议事与记录", "5.10.5-变更记录的保存载体.md", "ref10810#url",
     "10810", BIB_P, "CL-RM-500310",
     "变更记录的保存载体：完整改动记录在 source-changes 列表存档或 CVS 历史，网页日志只是选录。载体分层，存档与仓库为底本。"),
    ("V64.5.12.3", "5.12-OpenBSD 治理制度的长期稳定与变化", "5.12.3-发行序号的累计算法.md",
     "ref11172#url", "11172", BIB_I, "CL-RM-500311",
     "发行序号的累计算法：8.0 发布于 2026-10-20，官方页注明这是第 61 个发行版。序号是累计计数而非版本号推算。"),
    ("V64.5.12.1", "5.12-OpenBSD 治理制度的长期稳定与变化", "5.12.1-志愿开发的沿革自述.md",
     "ref11172#url", "11172", BIB_I, "CL-RM-500312",
     "志愿开发的沿革自述：官方首页自述项目完全由志愿者开发。志愿性写进首页的总述句。"),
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
               "2026-12-13 V64 补证批 b039）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b039\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b039，DOC_MINE，openbsd.org 官站复用）\n")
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