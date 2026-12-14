"""008-9 T317 标题五候选（V67 第 7 章 7.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C7d"

DATA = [
    ("V67.7.4.1", [
        ("基金会与捐款承担的场地住宿", 5, 4, 4, 4, 4, "两项来源明确"),
        ("基金会承担场地与住宿", 5, 4, 4, 4, 3, "以基金会立题"),
        ("场地住宿的资金来源", 4, 4, 4, 4, 4, "以来源立题"),
        ("住宿安排的细节", 4, 4, 4, 4, 4, "以细节立题"),
        ("成本分担的比例", 4, 3, 4, 3, 4, "以比例立题"),
    ]),
    ("V67.7.4.2", [
        ("开发者自付差旅为主的负担", 5, 4, 4, 4, 4, "判断明确"),
        ("开发者自付差旅的常态", 5, 4, 4, 4, 3, "以常态立题"),
        ("个人成本的负担结构", 5, 4, 4, 4, 3, "以结构立题"),
        ("差旅费用的量级", 4, 4, 4, 4, 4, "以量级立题"),
        ("自付比例的估计", 4, 3, 4, 3, 4, "以估计立题"),
    ]),
    ("V67.7.4.3", [
        ("个别届次的企业协助与场地", 5, 4, 4, 4, 4, "对象与内容明确"),
        ("企业协助的个别届次", 5, 4, 4, 4, 3, "以协助立题"),
        ("协助形式的清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("受助届次的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("企业角色的评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V67.7.4.4", [
        ("hackathons 页原文与出资方-议程之无明文", 5, 5, 4, 5, 4, "原文与负面判断可核"),
        ("场地赞助的承担主体", 5, 4, 4, 4, 4, "以主体立题"),
        ("免费场地的要约措辞", 5, 5, 4, 4, 4, "以措辞立题"),
        ("出资方不介入议程的无明文", 5, 5, 4, 4, 4, "以无明文立题"),
        ("openbsd-misc 检索未命中", 5, 5, 4, 4, 4, "以检索立题"),
    ]),
    ("V67.7.4.5", [
        ("资助中断时差旅难退的个人风险", 5, 4, 4, 4, 4, "风险判断明确"),
        ("资金中断的暴露面", 5, 4, 4, 4, 3, "以暴露面立题"),
        ("风险落在个人的机制", 5, 4, 4, 4, 3, "以机制立题"),
        ("退款政策的查核", 4, 4, 4, 4, 4, "以查核立题"),
        ("风险缓解的建议", 4, 3, 4, 3, 4, "以建议立题"),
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
    with open(f"{BASE}/V67-ch7d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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