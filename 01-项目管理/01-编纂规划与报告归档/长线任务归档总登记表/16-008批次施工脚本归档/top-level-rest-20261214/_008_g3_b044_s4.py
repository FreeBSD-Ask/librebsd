# -*- coding: utf-8 -*-
"""008-3 V64 b044 S4：ch8 DragonFly 团队／募捐十节落树。"""
import io

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第8章-DragonFly BSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_T = ("THE DRAGONFLY PROJECT. Team[EB/OL]. [2026-12-13]. "
         "https://www.dragonflybsd.org/team/.")
BIB_D = ("THE DRAGONFLY PROJECT. Donations[EB/OL]. [2026-12-13]. "
         "https://www.dragonflybsd.org/donations/.")

LAND = [
    ("V64.8.2.1", "8.2-FreeBSD 分叉后的项目组织", "8.2.1-地理上分散的团队.md", "ref10414#url",
     "10414", BIB_T, "CL-RM-500357",
     "地理上分散的团队：项目自述为地理分散人群组成的技术项目。组织形态先于制度文本存在。"),
    ("V64.8.2.2", "8.2-FreeBSD 分叉后的项目组织", "8.2.2-无准入限制的公开说法.md",
     "ref10414#url", "10414", BIB_T, "CL-RM-500358",
     "无准入限制的公开说法：贡献无门槛，除同侪标准外不限方式。准入程序以同侪标准替代。"),
    ("V64.8.2.4", "8.2-FreeBSD 分叉后的项目组织", "8.2.4-创始人的多重角色.md", "ref10414#url",
     "10414", BIB_T, "CL-RM-500360",
     "创始人的多重角色：创始者、首席代码贡献者、网站与在线资源维护者三职集于一身。"),
    ("V64.8.10.4", "8.10-Git 仓库与项目基础设施", "8.10.4-资金账户的个人持有.md",
     "ref10553#url", "10553", BIB_D, "CL-RM-500361",
     "资金账户的个人持有：捐款账户由 Dillon 个人分开管理。账户名义在个人，不在法人。"),
    ("V64.8.12.1", "8.12-尚无独立非营利基金会的制度背景", "8.12.1-未设非营利的自述.md",
     "ref10553#url", "10553", BIB_D, "CL-RM-500362",
     "未设非营利的自述：项目尚未注册非营利法人，捐赠无税收优惠。法人缺位由官方页明写。"),
    ("V64.8.12.2", "8.12-尚无独立非营利基金会的制度背景", "8.12.2-无税收优惠的后果.md",
     "ref10553#url", "10553", BIB_D, "CL-RM-500363",
     "无税收优惠的后果：捐赠不可扣税，只能走非可扣除通道。捐赠激励因此受限。"),
    ("V64.8.13.2", "8.13-无基金会时的替代资源形态：创始人主持与商业赞助", "8.13.2-捐赠名单的逐年公示.md",
     "ref10553#url", "10553", BIB_D, "CL-RM-500364",
     "捐赠名单的逐年公示：捐赠者按年列名、不设回链、明言非广告。公示是致谢而非营销。"),
    ("V64.8.13.3", "8.13-无基金会时的替代资源形态：创始人主持与商业赞助", "8.13.3-赞助形式的开放余地.md",
     "ref10553#url", "10553", BIB_D, "CL-RM-500365",
     "赞助形式的开放余地：悬赏页单列，欢迎赞助既有悬赏或另立新项。赞助形式对第三方开放。"),
    ("V64.8.13.4", "8.13-无基金会时的替代资源形态：创始人主持与商业赞助", "8.13.4-硬件捐赠的交易免责.md",
     "ref10553#url", "10553", BIB_D, "CL-RM-500366",
     "硬件捐赠的交易免责：交付争议由双方自理、项目免责。法人缺位下以免责条款划清责任。"),
    ("V64.8.13.1", "8.13-无基金会时的替代资源形态：创始人主持与商业赞助", "8.13.1-捐款的实际用途去向.md",
     "ref10553#url", "10553", BIB_D, "CL-RM-500359",
     "捐款的实际用途去向：捐款全部用于 DragonFly 的硬件或代码悬赏。用途被限定为两项。"),
]


def main() -> int:
    for sub, d, fn, anchor, rid, bib, cid, summary in LAND:
        md = f"{BASE_MD}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b044）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b044\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b044，DOC_MINE，dragonflybsd.org 官站）\n")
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