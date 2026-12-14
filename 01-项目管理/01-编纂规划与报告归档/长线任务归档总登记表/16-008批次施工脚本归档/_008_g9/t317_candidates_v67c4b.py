"""008-9 T317 标题五候选（V67 第 4 章 4.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C4b"

DATA = [
    ("V67.4.2.1", [
        ("两日论文场与前置教程结构", 5, 4, 4, 4, 4, "结构判断明确"),
        ("论文场次的两日结构", 5, 4, 4, 4, 3, "以两日立题"),
        ("教程与小型会议的前置", 5, 4, 4, 4, 3, "以前置立题"),
        ("日程表的逐日构成", 4, 5, 4, 4, 3, "以逐日立题"),
        ("场次时长统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.4.2.2", [
        ("教程前置、论文后置的分段", 5, 4, 4, 4, 4, "两段顺序明确"),
        ("教程与论文的分段安排", 5, 4, 4, 4, 3, "以分段立题"),
        ("学习与发表的分段逻辑", 5, 4, 4, 4, 3, "以逻辑立题"),
        ("两段日程的对照", 4, 5, 4, 4, 3, "以对照立题"),
        ("分段调整的记录", 4, 3, 4, 3, 4, "以记录立题"),
    ]),
    ("V67.4.2.3", [
        ("四项目归属的讲者构成", 5, 5, 4, 4, 4, "四项目点名"),
        ("讲者构成的项目归属", 5, 4, 4, 4, 4, "以归属立题"),
        ("DragonFly 在讲者中的位置", 4, 4, 4, 4, 4, "以项目立题"),
        ("讲者名单与项目分布", 4, 5, 4, 4, 4, "以名单立题"),
        ("项目间合作的程度", 4, 3, 4, 3, 4, "以程度立题"),
    ]),
    ("V67.4.2.4", [
        ("偏重部署与工程实践的主题", 5, 4, 4, 4, 4, "取向判断明确"),
        ("论文主题的工程取向", 5, 4, 4, 4, 3, "以取向立题"),
        ("纯理论论文比例有限", 5, 4, 4, 4, 3, "以比例立题"),
        ("论文主题分类统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("工程取向的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.4.2.5", [
        ("英语主体议程与 2007 日语专场教程", 5, 5, 5, 4, 4, "语言安排与例外可核"),
        ("议程语言的英语主体与日语例外", 5, 4, 4, 4, 4, "以例外立题"),
        ("论文与摘要限英文的规定", 5, 4, 4, 4, 4, "以规定立题"),
        ("地区语言的使用范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("语言政策的演变", 4, 3, 4, 3, 4, "以演变立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/4/%'"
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
    with open(f"{BASE}/V67-ch4b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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