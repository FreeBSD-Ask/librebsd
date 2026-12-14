"""008-9 T317 标题五候选（V67 第 3 章 3.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C3b"

DATA = [
    ("V67.3.2.1", [
        ("两日技术专场与会前聚焦小组日", 5, 4, 4, 4, 4, "两项安排明确"),
        ("议程形式的技术专场", 5, 4, 4, 4, 3, "以议程立题"),
        ("技术专场为主体的结构", 5, 4, 4, 4, 3, "以主体立题"),
        ("两日议程的场次表", 4, 5, 4, 4, 3, "以场次表立题"),
        ("会前日的安排", 4, 3, 4, 3, 4, "以会前日立题"),
    ]),
    ("V67.3.2.2", [
        ("论文报告与经验演讲的并存", 5, 4, 4, 4, 4, "两类形态明确"),
        ("演讲与论文的并存形态", 5, 4, 4, 4, 3, "以并存立题"),
        ("两类文本形态的差异", 5, 4, 4, 4, 3, "以差异立题"),
        ("演讲者与论文作者名单", 4, 5, 4, 4, 3, "以名单立题"),
        ("审稿方式的区别", 4, 3, 4, 3, 4, "以区别立题"),
    ]),
    ("V67.3.2.3", [
        ("会前一日的小规模深入讨论", 5, 4, 4, 4, 4, "安排判断明确"),
        ("聚焦小组日的安排", 5, 4, 4, 4, 3, "以安排立题"),
        ("讨论与培训两项用途", 4, 4, 4, 4, 4, "两项并列"),
        ("小组主题清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("参与人数与形式", 4, 4, 4, 4, 4, "以形式立题"),
    ]),
    ("V67.3.2.4", [
        ("基金会与本地委员会合办、赞助不改议程", 5, 5, 4, 4, 4, "两项判断明确"),
        ("赞助体系与议程边界", 5, 4, 4, 4, 4, "以边界立题"),
        ("议程独立性的证据", 5, 4, 4, 4, 4, "以证据立题"),
        ("赞助方名单", 4, 5, 4, 4, 4, "以名单立题"),
        ("合办双方的职责", 4, 4, 4, 4, 4, "以职责立题"),
    ]),
    ("V67.3.2.5", [
        ("Paul Schenkeveld 差旅资助的制度文本", 5, 5, 4, 5, 4, "专名、年份与原句可核"),
        ("差旅资助的制度文本", 5, 4, 4, 4, 4, "以制度立题"),
        ("受助统计缺失与影响无据", 5, 5, 4, 4, 4, "以缺失立题"),
        ("travel-grant 页的原文", 5, 5, 4, 4, 4, "以原文立题"),
        ("资助制度的沿革", 4, 3, 4, 3, 4, "以沿革立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/3/%'"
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
    with open(f"{BASE}/V67-ch3b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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