"""008-9 T317 标题五候选（V67 第 8 章 8.6，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C8f"

DATA = [
    ("V67.8.6.1", [
        ("注册费作为常规会议主要收入", 5, 4, 4, 4, 4, "判断明确"),
        ("注册费与赞助费的构成比重", 5, 4, 4, 4, 3, "以比重立题"),
        ("两项收入的构成", 4, 4, 4, 4, 4, "以构成立题"),
        ("收入结构的账目依据", 4, 5, 4, 4, 3, "以依据立题"),
        ("会费定价的档次", 4, 4, 4, 4, 4, "以档次立题"),
    ]),
    ("V67.8.6.2", [
        ("按层级分摊场地与技术成本", 5, 4, 4, 4, 4, "机制判断明确"),
        ("赞助层级的经费结构", 5, 4, 4, 4, 3, "以层级立题"),
        ("场地与技术两项成本", 5, 4, 4, 4, 3, "两项并列"),
        ("层级价目与权益", 4, 5, 4, 4, 3, "以价目立题"),
        ("分摊比例的估计", 4, 3, 4, 3, 4, "以估计立题"),
    ]),
    ("V67.8.6.3", [
        ("基金会补贴承担的差旅与场地缺口", 5, 4, 4, 4, 4, "两项用途明确"),
        ("基金会补贴的兜底", 5, 4, 4, 4, 3, "以兜底立题"),
        ("缺口规模的估计", 4, 3, 4, 3, 4, "以估计立题"),
        ("补贴申请的程序", 4, 4, 4, 4, 4, "以程序立题"),
        ("差额填补的比例", 4, 4, 4, 4, 4, "以比例立题"),
    ]),
    ("V67.8.6.4", [
        ("AsiaBSDCon 2024 学生与非学生费率原文", 5, 5, 5, 5, 4, "数字与原文可核"),
        ("学生费率的差价明文", 5, 4, 4, 4, 4, "以差价立题"),
        ("贡献学生另给免费票", 5, 4, 4, 4, 4, "以免费票立题"),
        ("收支说明未载、交叉补贴属推断", 5, 5, 4, 4, 4, "以推断立题"),
        ("费率表的结构", 4, 4, 4, 4, 4, "以结构立题"),
    ]),
    ("V67.8.6.5", [
        ("经费来源与议程决定权的独立", 5, 4, 4, 4, 4, "制度判断明确"),
        ("经费与议程的独立", 5, 4, 4, 4, 3, "以独立立题"),
        ("决定权归属的制度说明", 4, 4, 4, 4, 4, "以制度立题"),
        ("赞助方与议程的接触面", 4, 4, 4, 4, 4, "以接触面立题"),
        ("独立性的证据与限度", 4, 3, 4, 3, 4, "以限度立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/8/%'"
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
    with open(f"{BASE}/V67-ch8f.tsv", "w", encoding="utf-8", newline="\n") as fh:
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