# -*- coding: utf-8 -*-
"""008-3 V64 b031 S4：Foundation 四节落树。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第2章-FreeBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_ABOUT = ("FREEBSD FOUNDATION. About the Foundation[EB/OL]. [2026-12-12]. "
             "https://freebsdfoundation.org/about-us/about-the-foundation/.")
BIB_BY = ("FREEBSD PROJECT. Core Bylaws[EB/OL]. [2026-12-12]. "
          "https://www.freebsd.org/internal/bylaws/.")

JOBS = [
    ("V64.2.12.5", "2.12-基金会与 核心团队 的关系", "2.12.5-章程批准日的参照作用.md",
     "ref4370#0", BIB_BY, "CL-RM-500203",
     "章程批准日的参照作用：章程经活跃提交者表决于 2000 年 8 月 28 日通过，与法人设立年（2000）同期。两制并轨的时间参照由此确立，此后法人事务与项目章程可逐年对照。"),
    ("V64.2.8.1", "2.8-捐赠与筹资", "2.8.1-个人与企业并行的捐源.md",
     "ref11585#url", BIB_ABOUT, "CL-RM-500204",
     "个人与企业并行的捐源：资金来自个人与企业捐赠，无单一主导出资方。捐源结构并列，项目不必依附单一赞助者——并行的捐源是基金会独立性的物质基础。"),
    ("V64.2.9.1", "2.9-基金会年度报告与财务公开", "2.9.1-核心价值逐字的待核.md",
     "ref11585#url", BIB_ABOUT, "CL-RM-500205",
     "核心价值逐字可得：about 页列创新、透明、专业、质量与可信五条，透明原则的成文措辞为 open non-profit。此前“无 core values 逐字表”的判读可由本页修正，五条价值即公开的自我约束。"),
    ("V64.2.7.1", "2.7-基金会资助的三类活动：概览与制度角色", "2.7.1-开发宣传与基建三分.md",
     "ref11585#url", BIB_ABOUT, "CL-RM-500206",
     "资助活动的分类以官方页为准：社区与活动、软件开发、安全、质量保证、新人体验、培训与教育六类并置。“开发、宣传、基建三分”的口径过窄，官方页实列六类，分类应按页面原文校正。"),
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
               "2026-12-13 V64 补证批 b031）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        rid = "11585" if "ref11585" in anchor else "4370"
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b031\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b031，DOC_MINE，官方页复用）\n")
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