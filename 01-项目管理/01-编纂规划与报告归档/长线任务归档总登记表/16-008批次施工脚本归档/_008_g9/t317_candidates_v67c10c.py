"""008-9 T317 标题五候选（V67 第 10 章 10.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C10c"

DATA = [
    ("V67.10.3.1", [
        ("赞助不介入议程的制度隔离", 5, 4, 4, 4, 4, "制度判断明确"),
        ("赞助与议程的隔离", 5, 4, 4, 4, 3, "以隔离立题"),
        ("制度化安排的分析", 4, 3, 4, 3, 4, "以分析立题"),
        ("隔离条款的文本", 4, 5, 4, 4, 3, "以文本立题"),
        ("越界案例的检查", 4, 3, 4, 3, 4, "以检查立题"),
    ]),
    ("V67.10.3.2", [
        ("赞助政策的权限与禁区条款", 5, 5, 4, 4, 4, "两项内容点名"),
        ("赞助政策的明文条款", 5, 4, 4, 4, 4, "以明文立题"),
        ("条款清单的逐条对照", 4, 5, 4, 4, 4, "以对照立题"),
        ("政策修订的记录", 4, 3, 4, 3, 4, "以修订立题"),
        ("条款执行的程度", 4, 4, 4, 4, 4, "以程度立题"),
    ]),
    ("V67.10.3.3", [
        ("商业推销提案的排除条款", 5, 4, 4, 4, 4, "判断明确"),
        ("排除条款的适用范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("提案分类的标准", 4, 3, 4, 3, 4, "以标准立题"),
        ("被排除提案的实例", 4, 4, 4, 4, 4, "以实例立题"),
        ("排除的申诉途径", 4, 3, 4, 3, 4, "以途径立题"),
    ]),
    ("V67.10.3.4", [
        ("议程权归程序委员会的判断", 5, 4, 4, 4, 4, "归属判断明确"),
        ("议程设置权的实际归属", 5, 4, 4, 4, 3, "以归属立题"),
        ("委员会构成与议程倾向", 4, 4, 4, 4, 4, "以构成立题"),
        ("出资方参与的限度", 4, 3, 4, 3, 4, "以限度立题"),
        ("权力分配的文献依据", 4, 4, 4, 4, 4, "以依据立题"),
    ]),
    ("V67.10.3.5", [
        ("制度隔离的限度与产业关注影响", 5, 5, 4, 4, 4, "两项判断明确"),
        ("隔离限度的证据", 4, 4, 4, 4, 4, "以证据立题"),
        ("产业关注的形成路径", 4, 3, 4, 3, 4, "以路径立题"),
        ("隔离与影响的权衡", 4, 3, 4, 3, 4, "以权衡立题"),
        ("限度评估的方法", 4, 4, 4, 4, 4, "以方法立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/10/%'"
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
    with open(f"{BASE}/V67-ch10c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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