# -*- coding: utf-8 -*-
"""008-3 V64 b021 S4：FreeBSD 章程／resources 七节落树（ref4370/11583）。"""
import io
import os

BASE = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第1章-FreeBSD 项目治理"
DISC_L3 = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
           "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_BY = ("FREEBSD PROJECT. Core Bylaws[EB/OL]. [2026-12-12]. "
          "https://www.freebsd.org/internal/bylaws/.")
BIB_RES = ("FREEBSD PROJECT. Commit Bit and Project Resources Policy[EB/OL]. [2026-12-12]. "
           "https://www.freebsd.org/internal/resources/.")

JOBS = [
    ("V64.1.10.1", "1.10-提交者权限与项目资源管理", "1.10.1-资源管理权的集中归属.md",
     "ref11583#url", BIB_RES, "CL-RM-500099", "11583",
     "资源管理权集中于核心：项目资源（含提交位与用户账号）的授予与撤回由核心独占权威。官方政策页同时写明常态下核心把仓库级资源管理委任给各团队，但保留复核与改判权——权源仍在核心，委任只是行使方式。"),
    ("V64.1.11.1", "1.11-FreeBSD 核心章程的形成（2000）", "1.11.1-首部章程的批准日.md",
     "ref4370#0", BIB_BY, "CL-RM-500100", "4370",
     "章程的批准日：首部章程经活跃提交者表决于 2000 年 8 月 28 日通过。此后活跃提交者与核心的权界皆以此日为制度起算点，选举周期亦自 2000 年 9 月起算。"),
    ("V64.1.11.2", "1.11-FreeBSD 核心章程的形成（2000）", "1.11.2-活跃提交者的年度界定.md",
     "ref4370#0", BIB_BY, "CL-RM-500101", "4370",
     "活跃提交者的年度界定：最近十二个月在树中有提交者为活跃。选举人范围由此界定——不是所有历史上有过提交位的人，而是在过去一年实际动过树的人。"),
    ("V64.1.11.3", "1.11-FreeBSD 核心章程的形成（2000）", "1.11.3-章程解释权的行使.md",
     "ref4370#0", BIB_BY, "CL-RM-500102", "4370",
     "章程解释权的行使：核心得随时发布解释，以澄清条文歧义。解释与条文并列为判据，这是章程文本短、制度弹性大的制度设计。"),
    ("V64.1.11.4", "1.11-FreeBSD 核心章程的形成（2000）", "1.11.4-提前选举与届期重算.md",
     "ref4370#0", BIB_BY, "CL-RM-500103", "4370",
     "提前选举与届期重算：两条触发线——核心席位低于 7、三分之一活跃提交者请愿。2002-05-03 的解释又规定下一次选举恒定为上次选举后两年，提前选举使届期随之后移两年。"),
    ("V64.1.11.5", "1.11-FreeBSD 核心章程的形成（2000）", "1.11.5-章程修订的表决门槛.md",
     "ref4370#0", BIB_BY, "CL-RM-500104", "4370",
     "章程修订的表决门槛：三分之二多数且至少半数活跃提交者参与投票。门槛双高，修改章程既需压倒多数，也需足够参与率。"),
    ("V64.1.14.2", "1.14-1993–2026 年 FreeBSD 治理制度的调整", "1.14.2-核心席位的规模收缩.md",
     "ref4370#0", BIB_BY, "CL-RM-500105", "4370",
     "席位规模收缩：旧章程九席，新章程至多七名表决成员加两名无表决候补。治理单位变小，候补制度另设一层缓冲。"),
]

SUP_HEADER = "subsection_id\tkind\tref_id\tclaim_id\tsource_type\ttier\tblock_type\tbatch\tstatus\tnote"


def main() -> int:
    sup = "05-卷册大纲/映射/design/supplement/V64.tsv"
    if not os.path.exists(sup):
        io.open(sup, "w", encoding="utf-8", newline="\n").write(SUP_HEADER + "\n")
        print("created", sup)
    for sub, d, fn, anchor, bib, cid, rid, summary in JOBS:
        md = f"{BASE}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        assert "<!-- DOC_MINE" not in t, sub
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-12 V64 补证批 b021）\n\n"
               f"{summary}引文出处：{bib}；{DISC_L3}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open(sup, "a", encoding="utf-8", newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b021\tsupplemented"
            "\t联网查证：（2026-12-12 V64 补证批 b021，DOC_MINE，FreeBSD 官方页）\n")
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