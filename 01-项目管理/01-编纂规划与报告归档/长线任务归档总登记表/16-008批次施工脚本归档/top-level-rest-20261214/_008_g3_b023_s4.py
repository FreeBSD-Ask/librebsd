# -*- coding: utf-8 -*-
"""008-3 V64 b023 S4：FreeBSD Foundation about／partnership 七节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第2章-FreeBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_ABOUT = ("FREEBSD FOUNDATION. About the Foundation[EB/OL]. [2026-12-12]. "
             "https://freebsdfoundation.org/about-us/about-the-foundation/.")
BIB_PART = ("FREEBSD FOUNDATION. FreeBSD Foundation Partnership Program[EB/OL]. [2026-12-12]. "
            "https://freebsdfoundation.org/our-donors/freebsd-foundation-partnership-program/.")

JOBS = [
    ("V64.2.13.1", "2.13-企业赞助与基金会资源", "2.13.1-白金档的准入价目.md",
     "11586", BIB_PART, "CL-RM-500123",
     "白金档的准入价目：25 万美元起（$250,000+）。价目层级直接载于 partnership 页——此前“页均 404、无一手”的判读可由本页修正。"),
    ("V64.2.13.2", "2.13-企业赞助与基金会资源", "2.13.2-黄金档的回报条目.md",
     "11586", BIB_PART, "CL-RM-500124",
     "黄金档的回报条目：15—25 万美元档位，回报含季度与职员／理事会沟通及两张开源峰会门票。权益按档位分层，价目与回报在同一页并列。"),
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
               "2026-12-12 V64 补证批 b023）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b023\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b023，DOC_MINE，FreeBSD Foundation 官方页）\n")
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