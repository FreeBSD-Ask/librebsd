"""008-9 T317 标题五候选（V67 第 6 章 6.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C6e"

DATA = [
    ("V67.6.5.1", [
        ("2026 年五会议日期的实测排布", 5, 5, 5, 5, 4, "五个会议与日期可核"),
        ("会期排布的年度实况", 5, 4, 4, 4, 4, "以实况立题"),
        ("未见同日相撞的检查结果", 5, 4, 4, 4, 4, "以检查立题"),
        ("2026 年会议日历表", 5, 5, 4, 4, 4, "以日历表立题"),
        ("排布冲突的判定标准", 4, 3, 4, 3, 4, "以标准立题"),
    ]),
    ("V67.6.5.2", [
        ("并址会议的场地与注册共享", 5, 4, 4, 4, 4, "衔接方式明确"),
        ("合办与并址的技术衔接", 5, 4, 4, 4, 3, "以衔接立题"),
        ("共享场地与注册流程", 4, 4, 4, 4, 4, "两项并列"),
        ("并址案例清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("并址的组织成本", 4, 3, 4, 3, 4, "以成本立题"),
    ]),
    ("V67.6.5.3", [
        ("OSDI 2024 起与 ATC 并址的排期", 5, 5, 5, 5, 4, "年份、两会与变化可核"),
        ("操作系统会议的年度排期与并址", 5, 4, 4, 4, 4, "以排期立题"),
        ("SOSP 同年另办的并行", 5, 4, 4, 4, 4, "以并行立题"),
        ("按年交替旧制的废止", 5, 4, 4, 4, 4, "以废止立题"),
        ("会议日历的年度对照", 4, 5, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.6.5.4", [
        ("地区会议错开主场的节律", 5, 4, 4, 4, 4, "判断明确"),
        ("地区会议与主场的错峰", 5, 4, 4, 4, 3, "以错峰立题"),
        ("年度节律的形成", 5, 4, 4, 4, 3, "以节律立题"),
        ("错峰安排的年度表", 4, 5, 4, 4, 3, "以年度表立题"),
        ("节律的冲突案例", 4, 3, 4, 3, 4, "以案例立题"),
    ]),
    ("V67.6.5.5", [
        ("各会自设排期与并址的原文", 5, 5, 4, 5, 4, "原文与判断可核"),
        ("排期与并址的自设手段", 5, 4, 4, 4, 4, "以自设立题"),
        ("跨会议协调机构无一手表述", 5, 5, 4, 4, 4, "以无一手立题"),
        ("USENIX 原文的引证", 5, 5, 4, 4, 4, "以引证立题"),
        ("协调机制的可见限度", 4, 3, 4, 3, 4, "以限度立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/6/%'"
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
    with open(f"{BASE}/V67-ch6e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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