# -*- coding: utf-8 -*-
"""008-3 V64 b033 S4：NetBSD 基金会章程九节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第4章-NetBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_BY = ("THE NETBSD FOUNDATION. Bylaws of The NetBSD Foundation, Inc.[EB/OL]. "
          "[2026-12-12]. https://www.netbsd.org/foundation/bylaws.html.")
BIB_FO = ("THE NETBSD FOUNDATION. The NetBSD Foundation, Inc.[EB/OL]. [2026-12-12]. "
          "https://www.netbsd.org/foundation/.")

JOBS = [
    ("V64.4.2.2", "4.2-NetBSD 基金会的成立", "4.2.2-特拉华州的注册地.md",
     "ref11595#url", BIB_FO, "CL-RM-500234",
     "特拉华州的注册地：基金会依特拉华州法设立。注册地与营业地并不重合，法人身份以注册州为法律锚点。"),
    ("V64.4.2.3", "4.2-NetBSD 基金会的成立", "4.2.3-非营利的税法身份.md",
     "ref11595#url", BIB_FO, "CL-RM-500235",
     "非营利的税法身份：基金会依 501(c)(3) 条为非营利组织。免税身份由税法条款界定，与贸易协会不同类。"),
    ("V64.4.3.1", "4.3-基金会的法人性质", "4.3.1-非营利法团的自我限定.md",
     "ref11600#url", BIB_BY, "CL-RM-500236",
     "非营利法团的自我限定：章程开篇即自定为免税非营利法团。性质先于职权，职权条款由此推导。"),
    ("V64.4.3.2", "4.3-基金会的法人性质", "4.3.2-分润限制的明文规定.md",
     "ref11600#url", BIB_BY, "CL-RM-500237",
     "分润限制的明文规定：任何会员不得从基金会资金中获取私利。分配受禁，非营利性质落在资金条款上。"),
    ("V64.4.3.3", "4.3-基金会的法人性质", "4.3.3-资金交易的批核权.md",
     "ref11600#url", BIB_BY, "CL-RM-500238",
     "资金交易的批核权：可能惠及会员的资金往来须经理事会批准。批核权集中在理事会，例外交易也有程序。"),
    ("V64.4.3.4", "4.3-基金会的法人性质", "4.3.4-注册代理的登记要件.md",
     "ref11600#url", BIB_BY, "CL-RM-500239",
     "注册代理的登记要件：注册办事处与注册代理依特拉华州法登记，变更须向州务卿备案。法人身份的行政要件写进章程。"),
    ("V64.4.3.5", "4.3-基金会的法人性质", "4.3.5-责任限制与补偿两章.md",
     "ref11600#url", BIB_BY, "CL-RM-500240",
     "责任限制与补偿两章：章程设责任限制与补偿两章。董事就信托职责的金钱损害不负个人责任，为理事履职兜底。"),
    ("V64.4.4.1", "4.4-项目开发协议", "4.4.1-会员资格的协议前提.md",
     "ref11600#url", BIB_BY, "CL-RM-500241",
     "会员资格的协议前提：会员资格以签署 NetBSD Project Development 协议为条件。身份与文书绑定，签署是入会的门槛。"),
    ("V64.4.4.3", "4.4-项目开发协议", "4.4.3-签署即取得会员名分.md",
     "ref11600#url", BIB_BY, "CL-RM-500242",
     "签署即取得会员名分：签署开发协议者即称会员，名分不另发证书。文书本身即是身份凭证。"),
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
               "2026-12-13 V64 补证批 b033）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        rid = "11600" if "ref11600" in anchor else "11595"
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b033\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b033，DOC_MINE，NetBSD 章程／基金会页）\n")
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