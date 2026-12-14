# -*- coding: utf-8 -*-
"""008-3 V64 b025 S4：章程旧文本四节落树（ref4370）。"""
import io

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第1章-FreeBSD 项目治理"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB = ("FREEBSD PROJECT. Core Bylaws[EB/OL]. [2026-12-12]. "
       "https://www.freebsd.org/internal/bylaws/.")

JOBS = [
    ("V64.1.3.2", "1.3-提交者制度与核心团队的形成", "1.3.2-九人选举制的起草.md",
     "CL-RM-500135",
     "九人民选制的定型：章程把核心定为九名当选活跃提交者，提交者由此成为选举人。席位数量与选举人资格在首部章程里同时落定，起草时九人制与提交者投票是一组配套设计。"),
    ("V64.1.5.1", "1.5-核心团队选举制度", "1.5.1-首次选举的时点争议.md",
     "CL-RM-500136",
     "首次民选的时点为 2000 年 9 月：章程明载选举每两年一次、首次在 2000 年 9 月。1994 年自任名单属另一制度形态，不应与此混称——混称会把制度起点提前六年。"),
    ("V64.1.5.3", "1.5-核心团队选举制度", "1.5.3-三分之一请愿的提前改选.md",
     "CL-RM-500137",
     "三分之一请愿的提前改选：三分之一活跃提交者联署即可触发提前选举。选举权不只在届期投票，也在提前改选的动议权——这是章程给提交者的制度性不信任票通道。"),
    ("V64.1.5.5", "1.5-核心团队选举制度", "1.5.5-选举程序的四周窗口.md",
     "CL-RM-500138",
     "选举程序的固定节律：报名一周、投票四周、计票一周。三段程序各有时限，节律在章程里写成定式——四周投票窗口是这套节律的中段。"),
]


def main() -> int:
    for sub, d, fn, cid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: ref4370#0 -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V64 补证批 b025）\n\n"
               f"{summary}引文出处：{BIB}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t4370\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b025\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b025，DOC_MINE，FreeBSD 章程复用）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", "ref:4370", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())