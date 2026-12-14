"""008-9 T317 标题五候选（V67 第 2 章 2.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C2b"

DATA = [
    ("V67.2.2.1", [
        ("USENIX 主办并按届次编录的两届 BSDCon", 5, 5, 5, 4, 4, "主办方与编录方式可核"),
        ("USENIX 接办的两届 BSDCon", 5, 4, 4, 4, 4, "以接办立题"),
        ("系列延续至 2003 年", 5, 4, 4, 4, 4, "以延续立题"),
        ("届次与会议录的对应", 4, 4, 4, 4, 4, "以对应立题"),
        ("会议系列的沿革", 4, 3, 4, 3, 4, "以沿革立题"),
    ]),
    ("V67.2.2.2", [
        ("2002 年 Sam Leffler 主席与跨四项目的委员会", 5, 5, 5, 5, 4, "年份、人名与四项目可核"),
        ("会议主持阵容的跨项目构成", 5, 4, 4, 4, 4, "以构成立题"),
        ("主席与委员会的分工", 4, 4, 4, 4, 4, "以分工立题"),
        ("委员会名单与所属项目", 4, 5, 4, 4, 4, "以名单立题"),
        ("跨项目合作的意义", 4, 3, 4, 3, 4, "以意义立题"),
    ]),
    ("V67.2.2.3", [
        ("硬件、内核、文件系统、网络与管理的分场", 5, 5, 5, 4, 4, "五类分场点名"),
        ("裁判论文的技术分场", 5, 4, 4, 4, 4, "以分场立题"),
        ("分场结构的合理性", 4, 3, 4, 3, 4, "以合理性立题"),
        ("各场论文清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("分场与审稿人的匹配", 4, 4, 4, 4, 4, "以匹配立题"),
    ]),
    ("V67.2.2.4", [
        ("裁判论文与特邀演讲两条议程", 5, 4, 4, 4, 4, "两栏并列明确"),
        ("特邀演讲与裁判论文的分栏", 5, 4, 4, 4, 3, "以分栏立题"),
        ("栏目分工的说明", 4, 3, 4, 3, 4, "以分工立题"),
        ("演讲者名单", 4, 5, 4, 4, 3, "以名单立题"),
        ("两栏的审稿差异", 4, 4, 4, 4, 4, "以差异立题"),
    ]),
    ("V67.2.2.5", [
        ("2003 年格雷戈里·尼尔·夏皮罗主席与三大项目委员会", 5, 5, 5, 5, 4, "年份、人名与机构可核"),
        ("末期会议的程序委员会", 5, 4, 4, 4, 4, "以末期立题"),
        ("跨三大项目的委员会构成", 5, 4, 4, 4, 4, "以构成立题"),
        ("与 2002 年阵容的对照", 4, 5, 4, 4, 4, "以对照立题"),
        ("末期会议的议程", 4, 4, 4, 4, 4, "以议程立题"),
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
    with open(f"{BASE}/V67-ch2b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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