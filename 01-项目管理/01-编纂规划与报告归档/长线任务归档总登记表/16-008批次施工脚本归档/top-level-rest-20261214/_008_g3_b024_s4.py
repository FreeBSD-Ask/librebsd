# -*- coding: utf-8 -*-
"""008-3 V64 b024 S4：基金会 partnership 三节＋financials 两节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第2章-FreeBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_PART = ("FREEBSD FOUNDATION. FreeBSD Foundation Partnership Program[EB/OL]. [2026-12-12]. "
            "https://freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/.")
BIB_FIN = ("FREEBSD FOUNDATION. Financials[EB/OL]. [2026-12-12]. "
           "https://freebsdfoundation.org/about-us/about-the-foundation/financials/.")

JOBS = [
    ("V64.2.13.3", "2.13-企业赞助与基金会资源", "2.13.3-白银档的人数分级.md",
     "11586", BIB_PART, "CL-RM-500129",
     "白银档的人数分级：价目按员工规模五档递进，100 人以下 1 万美元起、万人以上 10 万美元。小企业以低门槛入场，大企业按规模支付——同一档位内部再按人数分级，是赞助制度里少见的规模定价。"),
    ("V64.2.13.4", "2.13-企业赞助与基金会资源", "2.13.4-赞助权益中的宣传位.md",
     "11586", BIB_PART, "CL-RM-500130",
     "赞助权益中的宣传位：合作营销项以基金会官网的品牌展示为首，社媒、期刊与博客的曝光再列其后。宣传资源按渠道分层，官网位是最先列出的权益。"),
    ("V64.2.13.5", "2.13-企业赞助与基金会资源", "2.13.5-企业联络人的设置.md",
     "11586", BIB_PART, "CL-RM-500131",
     "企业联络人的设置：白金档配专职基金会代表作为伙伴与项目／社区之间的联络人。联络人只设于最高档位，其余档位仅保留季度沟通——联络深度随档位递减。"),
    ("V64.2.9.2", "2.9-基金会年度报告与财务公开", "2.9.2-预算摘要的公开件.md",
     "11589", BIB_FIN, "CL-RM-500132",
     "预算摘要的公开件：financials 页按年度并置预算摘要、损益表与资产负债表（2024—2026）。摘要与完整文件同为公开件，年度报告的底账由此可核。"),
    ("V64.2.10.1", "2.10-基金会预算与财务报表公开", "2.10.1-年度预算的细目公开.md",
     "11589", BIB_FIN, "CL-RM-500133",
     "年度预算公开到摘要层级：2025 年度预算摘要与损益表并列公开，细目交由预算文件承载。页面本身只作入口，数字须在文件内核对——摘要公开不等于逐项细目公开。"),
]


def main() -> int:
    for sub, d, fn, rid, bib, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref{rid}#url -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V64 补证批 b024）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b024\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b024，DOC_MINE，FreeBSD Foundation 官方页）\n")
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