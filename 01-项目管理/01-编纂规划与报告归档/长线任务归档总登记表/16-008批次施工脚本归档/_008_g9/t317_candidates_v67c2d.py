"""008-9 T317 标题五候选（V67 第 2 章 2.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C2d"

DATA = [
    ("V67.2.4.1", [
        ("跨四项目的程序委员会构成", 5, 5, 5, 4, 4, "四项目点名"),
        ("程序委员会的跨项目构成", 5, 4, 4, 4, 4, "以跨项目立题"),
        ("代表性相对均衡的判断", 5, 4, 4, 4, 4, "以均衡立题"),
        ("委员名单与项目分布", 4, 5, 4, 4, 4, "以名单立题"),
        ("均衡度的衡量", 4, 3, 4, 3, 4, "以衡量立题"),
    ]),
    ("V67.2.4.2", [
        ("BSD 状态报告专场的环节", 5, 4, 5, 4, 4, "专场与提问明确"),
        ("BSD 状态报告的环节安排", 5, 4, 4, 4, 4, "以环节立题"),
        ("集中汇报与提问的流程", 4, 4, 4, 4, 4, "以流程立题"),
        ("状态报告的文本", 4, 5, 4, 4, 4, "以文本立题"),
        ("各项目报告的分工", 4, 4, 4, 4, 4, "以分工立题"),
    ]),
    ("V67.2.4.3", [
        ("企业雇员与项目志愿者的讲者并列", 5, 4, 4, 4, 4, "两类讲者明确"),
        ("企业讲者与项目讲者的并列", 5, 4, 4, 4, 3, "以并列立题"),
        ("工业与社区席位的分布", 5, 4, 4, 4, 3, "以分布立题"),
        ("讲者名单与所属机构", 4, 5, 4, 4, 3, "以名单立题"),
        ("席位比例的统计", 4, 4, 4, 4, 4, "以统计立题"),
    ]),
    ("V67.2.4.4", [
        ("按硬件、内核、文件系统与网络分场", 5, 5, 5, 4, 4, "四类分场点名"),
        ("议题按子系统分场", 5, 4, 4, 4, 4, "以分场立题"),
        ("分场与议题分布的对应", 5, 4, 4, 4, 4, "以对应立题"),
        ("分场的调整记录", 4, 4, 4, 4, 4, "以调整立题"),
        ("各场时长统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.2.4.5", [
        ("KAME 项目主持网络专场的议程席位", 5, 5, 5, 4, 4, "项目、场次与席位可核"),
        ("KAME 项目的议程席位", 5, 4, 4, 4, 4, "以席位立题"),
        ("亚洲项目的固定位置", 5, 4, 4, 4, 4, "以固定立题"),
        ("网络专场的议题清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("主持人与项目关系", 4, 4, 4, 4, 4, "以关系立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/2/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V67.{p[2]}.{p[3]}.{p[4]}"] = tu

    out = []
    for sid, cands in DATA:
        best_i, best_total, best_r = 1, -1, -1
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            total = t + c + s + d + r
            if t >= 4 and s >= 4 and (total > best_total or (total == best_total and r > best_r)):
                best_i, best_total, best_r = i, total, r
        for i, (title, t, c, s, d, r, reason) in enumerate(cands, 1):
            out.append({
                "target_uid": uid[sid], "subsection_id": sid, "candidate_no": i,
                "title": title, "T": t, "C": c, "S": s, "D": d, "R": r,
                "total": t + c + s + d + r, "selected": 1 if i == best_i else 0,
                "reason": reason if i == best_i else "", "batch": BATCH,
            })
    cols = ["target_uid", "subsection_id", "candidate_no", "title", "T", "C", "S", "D", "R",
            "total", "selected", "reason", "batch"]
    with open(f"{BASE}/V67-ch2d.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in out:
            fh.write("\t".join(str(r[c]) for c in cols) + "\n")
    for sid in {r["subsection_id"] for r in out}:
        sub = [r for r in out if r["subsection_id"] == sid]
        assert sum(r["selected"] for r in sub) == 1, sid
        sel = [r for r in sub if r["selected"]][0]
        assert sel["T"] >= 4 and sel["S"] >= 4, sid
        assert sel["total"] == max(r["total"] for r in sub), sid
    print("rows", len(out), "subsecs", len({r["subsection_id"] for r in out}))


if __name__ == "__main__":
    main()