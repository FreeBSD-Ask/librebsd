# -*- coding: utf-8 -*-
"""008-3 V64 b045 S4：ch7 十节落树。"""
import io

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第7章-OpenBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_H = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/")
BIB_B = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation Bylaws[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/foundation/bylaws.html.")
BIB_D = ("THE OPENBSD FOUNDATION. Donating to the Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/donations.html.")
BIB_M = ("THE OPENBSD FOUNDATION. Membership[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/membership.html.")
BIB_A = ("THE OPENBSD FOUNDATION. Foundation Activities[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/activities.html.")

LAND = [
    ("V64.7.4.1", "7.4-基金会的宗旨与支持范围", "7.4.1-宗旨条文的正式表述.md", "ref11519#url",
     "11519", BIB_H, "CL-RM-500374",
     "宗旨条文的正式表述：法人宗旨为支持、增进与维护基于 OpenBSD 的自由软件及其关联项目。"),
    ("V64.7.4.2", "7.4-基金会的宗旨与支持范围", "7.4.2-七项关联项目的列名.md", "ref11519#url",
     "11519", BIB_H, "CL-RM-500375",
     "七项关联项目的列名：OpenSSH、OpenBGPD、OpenNTPD、OpenSMTPD、LibreSSL、mandoc、rpki-client 七项列入法人关联范围。"),
    ("V64.7.11.3", "7.11-基金会与 OpenBSD 项目的关系", "7.11.3-项目页的公开背书.md",
     "ref11172#url", "11172", ("THE OPENBSD PROJECT. OpenBSD[EB/OL]. [2026-12-13]. https://www.openbsd.org/."), "CL-RM-500376",
     "项目页的公开背书：项目首页写明开发环境与开发者活动经基金会募集捐款资助——背书由项目页而非基金会页给出。"),
    ("V64.7.10.1", "7.10-基金会董事会与法人治理", "7.10.1-董事的选举与任期.md", "ref11611#url",
     "11611", BIB_B, "CL-RM-500377",
     "董事的选举与任期：董事当选任期至下次会员年会末止。任期按年更替。"),
    ("V64.7.10.3", "7.10-基金会董事会与法人治理", "7.10.3-会员提案的法定权.md", "ref11611#url",
     "11611", BIB_B, "CL-RM-500378",
     "会员提案的法定权：提案签满 5% 以上投票会员即可提名董事。会权含提名董事之权。"),
    ("V64.7.12.4", "7.12-基金会与 Theo de Raadt 的关系", "7.12.4-董事名册的公开记载.md",
     "ref11616#url", "11616", BIB_M, "CL-RM-500379",
     "董事名册的公开记载：名册公开列名二人（Westerback、Markatchev）并列联络信箱。"),
    ("V64.7.9.1", "7.9-个人捐赠与企业捐赠", "7.9.1-个人的定期小额捐.md", "ref11612#url",
     "11612", BIB_D, "CL-RM-500380",
     "个人的定期小额捐：提供 CAD／USD 定期月捐，自 10 起。定期小额渠道面向个人开放。"),
    ("V64.7.9.2", "7.9-个人捐赠与企业捐赠", "7.9.2-企业配捐的申请渠道.md", "ref11612#url",
     "11612", BIB_D, "CL-RM-500381",
     "企业配捐的申请渠道：基金会已注册 Benevity，用于企业员工配捐计划。企业配捐经第三方平台接入。"),
    ("V64.7.9.4", "7.9-个人捐赠与企业捐赠", "7.9.4-支票捐赠的票据开具.md", "ref11612#url",
     "11612", BIB_D, "CL-RM-500382",
     "支票捐赠的票据开具：500 美元以上支票捐赠应申请出具收据。收据有金额门槛。"),
    ("V64.7.14.3", "7.14-OpenBSD 基金会的长期资源治理", "7.14.3-捐赠总额的逐年披露.md",
     "ref10063#url", "10063", BIB_A, "CL-RM-500383",
     "捐赠总额的逐年披露：2021 年筹款新捐款 580 958 美元、支出 267 000 美元。年度总额与支出并置披露。"),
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
               "2026-12-13 V64 补证批 b045）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b045\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b045，DOC_MINE，openbsdfoundation.org）\n")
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