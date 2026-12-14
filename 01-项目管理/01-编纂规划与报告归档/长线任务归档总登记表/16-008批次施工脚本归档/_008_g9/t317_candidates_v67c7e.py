"""008-9 T317 标题五候选（V67 第 7 章 7.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C7e"

DATA = [
    ("V67.7.5.1", [
        ("会期一周的高提交密度", 5, 4, 4, 4, 4, "时段与判断明确"),
        ("代码产出的集中时段", 5, 4, 4, 4, 3, "以集中立题"),
        ("会期与平日密度的对照", 5, 4, 4, 4, 3, "以对照立题"),
        ("提交密度的统计方法", 4, 5, 4, 4, 3, "以方法立题"),
        ("集中产出的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.7.5.2", [
        ("官网历届表的专场分布与“核心子系统集中”之不合", 5, 5, 5, 5, 4, "实况与判断可核"),
        ("历届专场的分布实况", 5, 4, 4, 4, 4, "以实况立题"),
        ("p2k10–p2k25 的 ports 专场", 5, 5, 4, 4, 4, "届次区间可核"),
        ("n2k、h2k、f2k、l2k 子系统专场", 5, 5, 4, 4, 4, "四专场并列"),
        ("集中之说与分布的不尽合", 5, 4, 4, 4, 4, "以不合立题"),
    ]),
    ("V67.7.5.3", [
        ("写码中完成的现场审计", 5, 4, 4, 4, 4, "判断明确"),
        ("代码审计的现场职能", 5, 4, 4, 4, 3, "以现场立题"),
        ("审计与提交的合并", 5, 4, 4, 4, 3, "以合并立题"),
        ("审计流程的说明", 4, 4, 4, 4, 4, "以说明立题"),
        ("合并模式的利弊", 4, 3, 4, 3, 4, "以利弊立题"),
    ]),
    ("V67.7.5.4", [
        ("合并策略影响下的提交数", 5, 4, 4, 4, 4, "判断明确"),
        ("产出计量的口径问题", 5, 4, 4, 4, 3, "以口径立题"),
        ("口径说明的必要性", 5, 4, 4, 4, 3, "以必要性立题"),
        ("几种计量口径的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("行数与提交数的取舍", 4, 3, 4, 3, 4, "以取舍立题"),
    ]),
    ("V67.7.5.5", [
        ("会期产出与后续维护的检验", 5, 4, 4, 4, 4, "判断明确"),
        ("产出与后续维护的衔接", 5, 4, 4, 4, 3, "以衔接立题"),
        ("不以会期计功的史学态度", 5, 4, 4, 4, 3, "以态度立题"),
        ("后续维护的案例", 4, 5, 4, 4, 3, "以案例立题"),
        ("产出评价的指标", 4, 3, 4, 3, 4, "以指标立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/7/%'"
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
    with open(f"{BASE}/V67-ch7e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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