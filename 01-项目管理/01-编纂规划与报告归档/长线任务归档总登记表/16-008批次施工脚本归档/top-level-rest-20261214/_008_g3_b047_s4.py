# -*- coding: utf-8 -*-
"""008-3 V64 b047 S4：ch7 十节落树。"""
import io

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第7章-OpenBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_D = ("THE OPENBSD PROJECT. Donations[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/donations.html.")
BIB_A = ("THE OPENBSD FOUNDATION. Foundation Activities[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/activities.html.")
BIB_F = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/.")

LAND = [
    ("V64.7.1.4", "7.1-基金会成立前的项目资源形态（1995–2007）", "7.1.4-实物与机位的捐入.md",
     "ref10998#url", "10998", BIB_D, "CL-RM-500398",
     "实物与机位的捐入：资金或实物硬件也可径赠 OpenBSD 项目本身。实物捐赠有独立入口。"),
    ("V64.7.1.5", "7.1-基金会成立前的项目资源形态（1995–2007）", "7.1.5-大额捐赠的承接缺口.md",
     "ref10998#url", "10998", BIB_D, "CL-RM-500399",
     "大额捐赠的承接缺口：直接捐赠名单止于 2011 年，此后主要由基金会承接。名单更新式微，法人接管。"),
    ("V64.7.2.3", "7.2-OpenBSD 基金会的成立（2007）", "7.2.3-单一联络点的定位.md",
     "ref10998#url", "10998", BIB_D, "CL-RM-500400",
     "单一联络点的定位：基金会按政府核准的章程规则协助项目。单一法人承担对外联络。"),
    ("V64.7.2.5", "7.2-OpenBSD 基金会的成立（2007）", "7.2.5-小额捐赠的原有渠道.md",
     "ref10998#url", "10998", BIB_D, "CL-RM-500401",
     "小额捐赠的原有渠道：基金会收款渠道为支票、银行汇票、PayPal、PayPal 定期与 Benevity。"),
    ("V64.7.11.2", "7.11-基金会与 OpenBSD 项目的关系", "7.11.2-经费与决策的分流.md",
     "ref10998#url", "10998", BIB_D, "CL-RM-500402",
     "经费与决策的分流：直接捐赠被明确为赠予项目本身，与基金会无关。两条经费线互不统属。"),
    ("V64.7.11.4", "7.11-基金会与 OpenBSD 项目的关系", "7.11.4-直接赠予与法人捐赠并存.md",
     "ref10998#url", "10998", BIB_D, "CL-RM-500403",
     "直接赠予与法人捐赠并存：项目生态同在一把募款伞下。两条线并行而互不吞并。"),
    ("V64.7.11.5", "7.11-基金会与 OpenBSD 项目的关系", "7.11.5-法务接口的托付界分.md",
     "ref10998#url", "10998", BIB_D, "CL-RM-500404",
     "法务接口的托付界分：需严格格式收据者须联系董事，收据权在董事一侧。法务界分以董事为界。"),
    ("V64.7.7.2", "7.7-基础设施支出", "7.7.2-开发机与集群的采购分派.md",
     "ref10063#url", "10063", BIB_A, "CL-RM-500405",
     "开发机与集群的采购分派：基金会为需要特定资源的开发者采购开发机。采购按个体资源需求分派。"),
    ("V64.7.7.5", "7.7-基础设施支出", "7.7.5-基建预算的支出自陈.md",
     "ref11519#url", "11519", BIB_F, "CL-RM-500406",
     "基建预算的支出自陈：全部款项用于项目基建成本与开发活动。支出自陈限定在基建与活动两项。"),
    ("V64.7.8.2", "7.8-黑客松与开发者活动", "7.8.2-三地连办的会议布局.md",
     "ref10063#url", "10063", BIB_A, "CL-RM-500407",
     "三地连办的会议布局：2025 年连办日本（那霸）、英格兰、葡萄牙三地黑客松。地域布局按季分布。"),
]


def main() -> int:
    for sub, d, fn, anchor, rid, bib, cid, summary in LAND:
        md = f"{BASE_MD}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        if "<!-- DOC_MINE" in t:
            print("skip", sub)
            continue
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b047）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b047\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b047，DOC_MINE，openbsd.org donations／基金会页）\n")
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