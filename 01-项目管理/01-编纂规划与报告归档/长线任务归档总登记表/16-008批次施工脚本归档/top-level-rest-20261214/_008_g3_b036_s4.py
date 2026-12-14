# -*- coding: utf-8 -*-
"""008-3 V64 b036 S4：NetBSD 章程八节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第4章-NetBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = ("THE NETBSD FOUNDATION. Bylaws of The NetBSD Foundation, Inc.[EB/OL]. "
       "[2026-12-12]. https://www.netbsd.org/foundation/bylaws.html.")
BIB_FO = ("THE NETBSD FOUNDATION. The NetBSD Foundation, Inc.[EB/OL]. [2026-12-12]. "
          "https://www.netbsd.org/foundation/.")

JOBS = [
    ("V64.4.13.1", "4.13-基金会与技术自治", "4.13.1-宗旨限于推广开发.md", "ref11600#url",
     BIB, "CL-RM-500266",
     "宗旨限于推广开发：基金会宗旨为推广 NetBSD 操作系统与相关软件的开发。宗旨落在开发推广，不含技术裁决。"),
    ("V64.4.13.2", "4.13-基金会与技术自治", "4.13.2-技术评价的自我约束.md", "ref11600#url",
     BIB, "CL-RM-500267",
     "技术评价的自我约束：基金会应以技术优点为据宣传 NetBSD，官方声明与广告须经得起核对。宣传受技术标准约束，不得夸大。"),
    ("V64.4.13.3", "4.13-基金会与技术自治", "4.13.3-设计优先于功能堆叠.md", "ref11600#url",
     BIB, "CL-RM-500268",
     "设计优先于功能堆叠：基金会须以干净设计与良好架构为取，章程并明指以功能数量取胜的同类系统在代码管理上问题渐增。设计取向写成宗旨条款。"),
    ("V64.4.13.4", "4.13-基金会与技术自治", "4.13.4-稳定与测试的资源投入.md", "ref11600#url",
     BIB, "CL-RM-500269",
     "稳定与测试的资源投入：为达成高质量产品，基金会须在回归测试与发布测试上投入资源与指导。测试被列为须投入资源的宗旨方向。"),
    ("V64.4.13.5", "4.13-基金会与技术自治", "4.13.5-会员对章程的最终否决权.md", "ref11600#url",
     BIB, "CL-RM-500270",
     "会员对章程的最终否决权：章程修订的批准须获活跃会员 51% 赞成票。技术自治受会员表决约束，最终否决权在会员。"),
    ("V64.4.14.1", "4.14-NetBSD 基金会的制度演变", "4.14.1-章程自毁条款的远期设计.md",
     "ref11600#url", BIB, "CL-RM-500271",
     "章程自毁条款的远期设计：活跃会员达五百人时须拟新宪并以 75% 表决整体批准，旧章程在达标一年后废止。制度预设了换代，规模设自毁条款。"),
    ("V64.4.7.4", "4.7-Board 与 核心团队 的关系", "4.7.4-技术决议的裁断主体.md",
     "ref11600#url", BIB, "CL-RM-500272",
     "技术决议的裁断主体：基金会宗旨是推广开发，章程未赋其技术裁决权。技术决议留在核心一侧，法人不裁断技术。"),
    ("V64.4.9.1", "4.9-服务器、基础设施与项目资源", "4.9.1-服务器的法人所有权.md",
     "ref11595#url", BIB_FO, "CL-RM-500273",
     "服务器的法人所有权：项目所用服务器部分归基金会所有。硬件资产的权属清晰，法人持有使托管有法律主体。"),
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
               "2026-12-13 V64 补证批 b036）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        rid = "11600" if "ref11600" in anchor else "11595"
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b036\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b036，DOC_MINE，NetBSD 章程复用）\n")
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