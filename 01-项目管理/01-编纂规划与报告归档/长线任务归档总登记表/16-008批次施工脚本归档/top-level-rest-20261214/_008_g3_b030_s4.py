# -*- coding: utf-8 -*-
"""008-3 V64 b030 S4：四节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第3章-NetBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_CORE = ("THE NETBSD FOUNDATION. NetBSD Core Group[EB/OL]. [2026-12-12]. "
            "https://www.netbsd.org/people/core.html.")
BIB_FO = ("THE NETBSD FOUNDATION. The NetBSD Foundation, Inc.[EB/OL]. [2026-12-12]. "
          "https://www.netbsd.org/foundation/.")
BIB_CO = ("THE NETBSD FOUNDATION. Executive Committees of The NetBSD Foundation[EB/OL]. "
          "[2026-12-12]. https://www.netbsd.org/foundation/executive-committees.html.")

JOBS = [
    ("V64.3.3.4", "3.3-核心团队的形成", "3.3.4-核心对外的单一联络口.md",
     "ref11591#url", BIB_CORE, "CL-RM-500191",
     "核心对外的单一联络口：核心组以 core@NetBSD.org 单一邮箱对外受理。对外接口唯一，避免多头接洽——任何外部询问只须认这一个地址。"),
    ("V64.3.10.2", "3.10-技术自治与项目整体管理", "3.10.2-核心对整体的把关.md",
     "ref11591#url", BIB_CORE, "CL-RM-500192",
     "核心对整体的把关：核心以技术管理层身份对项目整体负责——设定方向与目标、推广兴趣并审议架构问题。把关的对象是整个系统的可行性，而非单个补丁。"),
    ("V64.3.12.1", "3.12-NetBSD 治理结构的分工形态", "3.12.1-技术管理与法人事务的分工.md",
     "ref11595#url", BIB_FO, "CL-RM-500193",
     "技术管理与法人事务的分工：基金会作为法人实体拥有部分服务器、受理捐赠并管理版权；技术面归核心。两权分立——法人管外事、核心管内务。"),
    ("V64.3.9.1", "3.9-项目委员会与局部管理", "3.9.1-各组的名义与邮箱.md",
     "ref11596#url", BIB_CO, "CL-RM-500194",
     "各组的名义与邮箱：各委员会以邮箱为标识（如 core@NetBSD.org），组名即职能名。委员会目录以邮箱加职能的方式列名，联络入口与职能声明合一。"),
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
               "2026-12-13 V64 补证批 b030）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        rid = {"ref11591": "11591", "ref11595": "11595", "ref11596": "11596"}[anchor.split("#")[0]]
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b030\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b030，DOC_MINE，NetBSD 官方页复用）\n")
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