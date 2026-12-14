# -*- coding: utf-8 -*-
"""008-3 V64 b042 S4：ch7 基金会法人治理十节落树。"""
import io

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第7章-OpenBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_H = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/.")
BIB_B = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation Bylaws[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/foundation/bylaws.html.")
BIB_D = ("THE OPENBSD FOUNDATION. Donating to the Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/donations.html.")

LAND = [
    ("V64.7.3.2", "7.3-加拿大非营利法人身份", "7.3.2-章程所依的联邦法.md", "ref11519#url",
     "11519", BIB_H, "CL-RM-500332",
     "章程所依的联邦法：基金会自述为加拿大非牟利公司，支持 OpenBSD 与相关项目。法人身份以联邦公司法人的形式存在。"),
    ("V64.7.3.1", "7.3-加拿大非营利法人身份", "7.3.1-联邦法团的注册性质.md", "ref11611#url",
     "11611", BIB_B, "CL-RM-500333",
     "联邦法团注册性质：章程所依为《加拿大非营利公司法》（S.C. 2009, c. 23）。机构按联邦法注册，法团性质由此确定。"),
    ("V64.7.1.3", "7.1-基金会成立前的项目资源形态（1995–2007）", "7.1.3-加拿大税制的抵税限制.md",
     "ref11612#url", "11612", BIB_D, "CL-RM-500334",
     "加拿大税制的抵税限制：基金会自述非注册慈善机构，不签发可扣税收据。收据不可扣税，抵税路径因此收窄。"),
    ("V64.7.3.3", "7.3-加拿大非营利法人身份", "7.3.3-非慈善机构的自我说明.md", "ref11612#url",
     "11612", BIB_D, "CL-RM-500335",
     "非慈善机构的自我说明：基金会明确自述非注册慈善机构。身份表述刻意避开慈善定性。"),
    ("V64.7.3.4", "7.3-加拿大非营利法人身份", "7.3.4-收入用途限于宗旨.md", "ref11612#url",
     "11612", BIB_D, "CL-RM-500336",
     "收入用途限于宗旨：捐款须用于章程宗旨，运营开销为例外。用途被锁定在宗旨范围内。"),
    ("V64.7.3.5", "7.3-加拿大非营利法人身份", "7.3.5-章程会员的单一类别.md", "ref11611#url",
     "11611", BIB_B, "CL-RM-500337",
     "章程会员的单一类别：章程明定单一会员类别。会员无分级，治理权在单类中均分。"),
    ("V64.7.10.2", "7.10-基金会董事会与法人治理", "7.10.2-特别决议的表决比例.md", "ref11611#url",
     "11611", BIB_B, "CL-RM-500338",
     "特别决议的表决比例：特别决议须到会投票三分之二以上多数。特别事项的门槛高于普通多数。"),
    ("V64.7.10.4", "7.10-基金会董事会与法人治理", "7.10.4-会员会费的全免规定.md", "ref11611#url",
     "11611", BIB_B, "CL-RM-500339",
     "会员会费的全免规定：章程明定会员无须缴纳会费。零会费使参与门槛最低。"),
    ("V64.7.10.5", "7.10-基金会董事会与法人治理", "7.10.5-会员特别会议的召集义务.md",
     "ref11611#url", "11611", BIB_B, "CL-RM-500340",
     "会员特别会议的召集义务：会员持 5% 以上表决权可书面请召特别会员会，董事会应召。会权在会员一侧。"),
    ("V64.7.13.2", "7.13-基金会与技术决策的边界", "7.13.2-经费按需分配的原则.md", "ref11612#url",
     "11612", BIB_D, "CL-RM-500341",
     "经费按需分配的原则：经费与开发团队协作用于最需之处，通常为基建与黑客松。按需而非固定科目。"),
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
               "2026-12-13 V64 补证批 b042）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b042\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b042，DOC_MINE，openbsdfoundation.org 官站）\n")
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