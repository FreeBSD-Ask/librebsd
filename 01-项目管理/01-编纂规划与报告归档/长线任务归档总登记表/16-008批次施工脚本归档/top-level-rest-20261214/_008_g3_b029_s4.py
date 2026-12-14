# -*- coding: utf-8 -*-
"""008-3 V64 b029 S4：NetBSD 章程五节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第3章-NetBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = ("THE NETBSD FOUNDATION. Bylaws of The NetBSD Foundation, Inc.[EB/OL]. "
       "[2026-12-12]. https://www.netbsd.org/foundation/bylaws.html.")

JOBS = [
    ("V64.3.6.1", "3.6-活跃成员与项目参与", "3.6.1-活跃成员的十二月线.md",
     "CL-RM-500186",
     "活跃成员的十二月线：以最近十二个月在源码树中有提交为界，且须本人愿意被计入。活跃是客观提交与主观意愿的双重条件，投票权随之取得。"),
    ("V64.3.6.2", "3.6-活跃成员与项目参与", "3.6.2-三十天异议期的设置.md",
     "CL-RM-500187",
     "三十天异议期的设置：名册公布后会员有三十天声明退出。异议期给了会员退出活跃名单的窗口，名单不是单向认定。"),
    ("V64.3.6.3", "3.6-活跃成员与项目参与", "3.6.3-未达门槛者的申诉.md",
     "CL-RM-500188",
     "未达门槛者的申诉：未达十二个月门槛但希望计入活跃者，可向理事会申诉说明理由。申诉通道为门槛之外的例外保留入口。"),
    ("V64.3.6.5", "3.6-活跃成员与项目参与", "3.6.5-五百人触发的制宪门槛.md",
     "CL-RM-500189",
     "五百人触发的制宪门槛：活跃会员达五百人即须另拟新宪，经 75% 表决整体批准。规模设自毁条款，五百人是制度切换的临界点。"),
    ("V64.3.12.5", "3.12-NetBSD 治理结构的分工形态", "3.12.5-章程的可读性要求.md",
     "CL-RM-500190",
     "章程的可读性要求：章程与相关文书须整体篇幅有限，使会员三个月内可凭合理努力通读。可读性被写成制度义务，复杂度设上限。"),
]


def main() -> int:
    for sub, d, fn, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref11600#url -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b029）\n\n"
               f"{summary}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t11600\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b029\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b029，DOC_MINE，NetBSD 章程页）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", "ref:11600", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())