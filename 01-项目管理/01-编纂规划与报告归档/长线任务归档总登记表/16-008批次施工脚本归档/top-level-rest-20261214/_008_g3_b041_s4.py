# -*- coding: utf-8 -*-
"""008-3 V64 b041 S4：ch6 九节落树。"""
import io

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第6章-Theo de Raadt 与 OpenBSD 的个人领导结构"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_H = ("THE OPENBSD PROJECT. Hackathons[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/hackathons.html.")
BIB_G = ("THE OPENBSD PROJECT. Project Goals[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/goals.html.")
BIB_I = ("THE OPENBSD PROJECT. OpenBSD[EB/OL]. [2026-12-13]. https://www.openbsd.org/.")
BIB_P = ("THE OPENBSD PROJECT. Copyright Policy[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/policy.html.")
BIB_C = ("THE OPENBSD PROJECT. OpenBSD -current Changelog[EB/OL]. [2026-12-13]. "
         "https://www.openbsd.org/plus.html.")
BIB_B = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation Bylaws[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/foundation/bylaws.html.")
BIB_F = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/.")

LAND = [
    ("V64.6.3.1", "6.3-创始人与长期项目领导", "6.3.1-创始人身份的联络方式.md", "ref10064#url",
     "10064", BIB_H, "CL-RM-500319",
     "创始人身份的联络方式：官方页把活动资助与差旅事项的联络人写为 Theo 本人。个人即对外接口，联络通道落在个人而非机构。"),
    ("V64.6.4.2", "6.4-项目方向与个人领导", "6.4.2-去政治化的路线声明.md", "ref10802#url",
     "10802", BIB_G, "CL-RM-500320",
     "去政治化的路线声明：路线声明要求尽量去政治化，解决方案依技术优点定案。这是项目层面的路线，与个人好恶分置。"),
    ("V64.6.4.3", "6.4-项目方向与个人领导", "6.4.3-加密整合的路线选择.md", "ref11172#url",
     "11172", BIB_I, "CL-RM-500321",
     "加密整合的路线选择：首页自述把集成加密列为着力方向，并称 OpenSSH 出自 OpenBSD。路线选择被写成自我陈述。"),
    ("V64.6.4.4", "6.4-项目方向与个人领导", "6.4.4-安全优先的路线提法.md", "ref10802#url",
     "10802", BIB_G, "CL-RM-500322",
     "安全优先的路线提法：安全优先被写成首要目标，抢在他人之前修复问题，力争最安全操作系统。"),
    ("V64.6.5.4", "6.5-技术决策与实际权力分布", "6.5.4-许可政策的简易性.md", "ref10672#url",
     "10672", BIB_P, "CL-RM-500323",
     "许可政策的简易性：许可政策自述简易，代码可被任何人为任何目的使用、复制、修改、分发。简易性是对外自我定位。"),
    ("V64.6.6.3", "6.6-个人领导与子系统责任制", "6.6.3-分工协调的会聚场所.md", "ref10064#url",
     "10064", BIB_H, "CL-RM-500324",
     "分工协调的会聚场所：黑客松把需要洽谈想法的人同室聚集。会聚场所与日常邮件异步协作互为补充。"),
    ("V64.6.8.3", "6.8-提交者权限、代码审查与领导权", "6.8.3-改动即时上网的佐证.md",
     "ref10810#url", "10810", BIB_C, "CL-RM-500325",
     "改动即时上网的佐证：当前改动即时登载于变更日志，宣称涵盖重要且用户可见者。改动以日志形式即时可查。"),
    ("V64.6.12.2", "6.12-个人领导与项目制度化", "6.12.2-基金会自有章程的成文.md",
     "ref11611#url", "11611", BIB_B, "CL-RM-500326",
     "基金会自有章程的成文：基金会自有章程为成文 txt 本，官方页转录全文并引加拿大 Not-For-Profit Corporations Act。制度成文有正式文本。"),
    ("V64.6.12.4", "6.12-个人领导与项目制度化", "6.12.4-非慈善机构的身份表述.md",
     "ref11519#url", "11519", BIB_F, "CL-RM-500327",
     "非慈善机构的身份表述：基金会身份表述为加拿大非牟利公司，支持 OpenBSD 及相关项目。不是慈善机构，身份以法人公司形式表述。"),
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
               "2026-12-13 V64 补证批 b041）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b041\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b041，DOC_MINE，openbsd 官网／基金会官网复用）\n")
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