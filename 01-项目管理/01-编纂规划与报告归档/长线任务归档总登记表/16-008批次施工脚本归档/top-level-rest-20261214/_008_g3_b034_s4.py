# -*- coding: utf-8 -*-
"""008-3 V64 b034 S4：NetBSD 基金会章程九节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第4章-NetBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = ("THE NETBSD FOUNDATION. Bylaws of The NetBSD Foundation, Inc.[EB/OL]. "
       "[2026-12-12]. https://www.netbsd.org/foundation/bylaws.html.")

JOBS = [
    ("V64.4.4.4", "4.4-项目开发协议", "4.4.4-退会与表决权的连带.md", "CL-RM-500244",
     "退会与表决权的连带：退会或除名即丧失会员资格连同全部表决权。权利随身份终止，表决权不能脱离会员身份独立存续。"),
    ("V64.4.4.5", "4.4-项目开发协议", "4.4.5-章程文本的对外可得.md", "CL-RM-500245",
     "章程文本的对外可得：章程与附属文书须以最易得的媒介对公众开放。公开性写成制度义务，法人文本不设内部版本。"),
    ("V64.4.5.3", "4.5-基金会成员", "4.5.3-名誉会员的提名授予.md", "CL-RM-500246",
     "名誉会员的提名授予：理事会可提名名誉会员，候选者为曾显示领导力、深受社群敬重者。授予权在理事会，标准是领导力与社群敬重。"),
    ("V64.4.5.4", "4.5-基金会成员", "4.5.4-自愿退会的通知程序.md", "CL-RM-500247",
     "自愿退会的通知程序：会员可随时以书面或电子通知向职员退会。程序极简——一纸通知即可，无冷却期或审批。"),
    ("V64.4.5.5", "4.5-基金会成员", "4.5.5-除名后的重新申请.md", "CL-RM-500248",
     "除名后的重新申请：退会或除名者可按章程重新申请会员。不作永久禁入——退出不是身份的终局。"),
    ("V64.4.6.1", "4.6-基金会 Board", "4.6.1-理事会由开发者选出.md", "CL-RM-500249",
     "理事会由开发者选出：理事依章程第七条程序由会员投票选出。法人权力源于技术共同体，理事的合法性来自会员选票。"),
    ("V64.4.6.2", "4.6-基金会 Board", "4.6.2-选举管理人的设置.md", "CL-RM-500250",
     "选举管理人的设置：选举管理人由理事会从活跃会员志愿者中以可独立验证的公平方法选出。方法须公示名单与算法，随机源不可预知。"),
    ("V64.4.6.3", "4.6-基金会 Board", "4.6.3-验证人的随机遴选.md", "CL-RM-500251",
     "验证人的随机遴选：选举验证人由选举管理人从活跃会员志愿者中随机抽出。遴选是随机的，验证过程可公开复查。"),
    ("V64.4.8.1", "4.8-基金会执行机构", "4.8.1-职员的法定四职配置.md", "CL-RM-500252",
     "职员的法定配置：基金会职员由理事会任命，章程列会长、秘书、司库三职为必需，主席／副会长等为可选。“四职”应为三必需加可选，按章程原文校正。"),
]


def main() -> int:
    for sub, d, fn, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref11600#url -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b034）\n\n"
               f"{summary}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t11600\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b034\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b034，DOC_MINE，NetBSD 章程复用）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", "ref:11600", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())