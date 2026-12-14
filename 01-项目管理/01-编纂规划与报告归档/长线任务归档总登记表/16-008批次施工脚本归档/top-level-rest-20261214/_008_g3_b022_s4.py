# -*- coding: utf-8 -*-
"""008-3 V64 b022 S4：FreeBSD CoC 四节＋新章程五节落树（ref3911/4370 复用）。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第1章-FreeBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_COC = ("FREEBSD PROJECT. FreeBSD Community Code of Conduct[EB/OL]. (2020-06-09)[2026-12-12]. "
           "https://www.freebsd.org/internal/code-of-conduct/.")
BIB_BY = ("FREEBSD PROJECT. Core Bylaws[EB/OL]. [2026-12-12]. "
          "https://www.freebsd.org/internal/bylaws/.")

JOBS = [
    ("V64.1.12.1", "1.12-行为准则的三代文本（2015、2018、2020）", "1.12.1-现行文本的派生链条.md",
     "CL-RM-500108", BIB_COC,
     "现行准则自述其派生链：LLVM 项目草案 CoC、Django 项目 CoC 与 Speak Up! 篇幅措辞。官方页把三级来源一并列出，派生链条本身即是文本的出处声明——现行文本处在这条链的末端，三层来源各有其原始语境。"),
    ("V64.1.12.2", "1.12-行为准则的三代文本（2015、2018、2020）", "1.12.2-公开日期与文本代际.md",
     "CL-RM-500109", BIB_COC,
     "公布日期单独标注于准则页：2020-06-09。这个日期是判定文本代际的参照点——页面的最后修改日期（2023-06-22）只记编辑活动，公布日期才标志一代文本的起点。"),
    ("V64.1.12.4", "1.12-行为准则的三代文本（2015、2018、2020）", "1.12.4-受理渠道的单一入口.md",
     "CL-RM-500110", BIB_COC,
     "受理渠道的单一入口：违规报告统一投往 conduct@FreeBSD.org 邮箱，不设分散入口。准则页与报告指南页的邮箱措辞一致，委员会统一受理，避免多口径受理带来的处置分歧。"),
    ("V64.1.12.5", "1.12-行为准则的三代文本（2015、2018、2020）", "1.12.5-准则适用的场所清单.md",
     "CL-RM-500111", BIB_COC,
     "适用场所清单：在线聊天、邮件列表、缺陷跟踪、开发者会议与社交活动，以及项目创建的其他沟通场所。清单以“项目管理的所有空间”为总纲，场所的列举是外延而非封闭定义。"),
    ("V64.1.13.1", "1.13-核心章程改革（2026）", "1.13.1-新章程的两年过渡期.md",
     "CL-RM-500112", BIB_BY,
     "新章程的过渡期：默认 2028 年生效；2026 年选出的核心得以全体三分之二决定即刻生效并向社区公告。过渡期保留例外通道，但把默认生效时点推后两年，旧条文在此期间仍有效。"),
    ("V64.1.13.2", "1.13-核心章程改革（2026）", "1.13.2-七名表决成员与两名候补.md",
     "CL-RM-500113", BIB_BY,
     "新制的核心构成：至多七名表决成员加两名无表决候补，候补参与议事与讨论但不投票。席位结构由此分为表决层与缓冲层，补缺以候补递补、候补空缺不补。"),
    ("V64.1.13.3", "1.13-核心章程改革（2026）", "1.13.3-年度选举的周期重置.md",
     "CL-RM-500114", BIB_BY,
     "选举周期重置：新章程改年度选举，周期由两年缩为一年。选举流程并被固定为八周、最迟不晚于五月第二个星期三结束，周期重置同时收紧了时间表。"),
    ("V64.1.13.4", "1.13-核心章程改革（2026）", "1.13.4-投票资格的认定基准.md",
     "CL-RM-500115", BIB_BY,
     "投票资格的认定基准：持有 src、ports 或 doc 提交位、近十二个月在主分支有提交的活跃贡献者，并含在任核心成员；资格以登记期开始时点认定。基准同时覆盖三大仓库，并把在任核心嵌入资格定义。"),
    ("V64.1.13.5", "1.13-核心章程改革（2026）", "1.13.5-三分之二即刻生效条款.md",
     "CL-RM-500116", BIB_BY,
     "三分之二即刻生效条款改变选举日程：下次选举原定 2028 年 4—5 月，若新核心决意立即施行新章程，则提前至 2027 年 4—5 月。即刻生效不只是文本生效，也把选举周期与席位分配一并前移。"),
]


def main() -> int:
    for sub, d, fn, cid, bib, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        anchor = "ref3911#0" if sub.startswith("V64.1.12") else "ref4370#0"
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V64 补证批 b022）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{'3911' if sub.startswith('V64.1.12') else '4370'}\t{cid}"
            "\tofficial_doc\tprimary\tD2\tsupp-V64-b022\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b022，DOC_MINE，FreeBSD 官方页复用）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = ("supplemented", "doc_mine",
                                          "ref:3911" if sub.startswith("V64.1.12") else "ref:4370",
                                          cid)
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())