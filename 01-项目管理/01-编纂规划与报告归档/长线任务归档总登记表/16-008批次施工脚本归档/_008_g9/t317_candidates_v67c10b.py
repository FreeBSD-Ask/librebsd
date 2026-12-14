"""008-9 T317 标题五候选（V67 第 10 章 10.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C10b"

DATA = [
    ("V67.10.2.1", [
        ("签证与入境政策的跨境限制", 5, 4, 4, 4, 4, "判断明确"),
        ("签证与跨境流动的限制", 5, 4, 4, 4, 3, "以签证立题"),
        ("非技术门槛的性质", 4, 3, 4, 3, 4, "以性质立题"),
        ("各国签证难度的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("邀请函与手续的应对", 4, 3, 4, 3, 4, "以应对立题"),
    ]),
    ("V67.10.2.2", [
        ("自付差旅的成本门槛", 5, 4, 4, 4, 4, "判断明确"),
        ("差旅成本的自付比例", 5, 4, 4, 4, 3, "以比例立题"),
        ("成本构成的实质门槛", 4, 3, 4, 3, 4, "以门槛立题"),
        ("差旅费用的量级", 4, 4, 4, 4, 4, "以量级立题"),
        ("资助与自付的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.10.2.3", [
        ("学生资助的有限覆盖", 5, 4, 4, 4, 4, "判断明确"),
        ("未覆盖全额的缺口", 5, 4, 4, 4, 3, "以缺口立题"),
        ("资助项目清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("受助比例统计", 4, 3, 4, 3, 4, "以统计立题"),
        ("缺口填补的途径", 4, 3, 4, 3, 4, "以途径立题"),
    ]),
    ("V67.10.2.4", [
        ("须申请并陈述用途的资助", 5, 4, 4, 4, 4, "流程判断明确"),
        ("旅行资助的申请门槛", 5, 4, 4, 4, 3, "以申请立题"),
        ("文书能力作为门槛", 5, 4, 4, 4, 3, "以能力立题"),
        ("申请表单的字段", 4, 5, 4, 4, 3, "以表单立题"),
        ("评审标准说明", 4, 3, 4, 3, 4, "以标准立题"),
    ]),
    ("V67.10.2.5", [
        ("签证差旅与资历的累积排他", 5, 5, 4, 4, 4, "三项叠加明确"),
        ("参与门槛的累积效应", 5, 4, 4, 4, 4, "以累积立题"),
        ("叠加机制的分析", 4, 3, 4, 3, 4, "以分析立题"),
        ("各门槛的权重", 4, 3, 4, 3, 4, "以权重立题"),
        ("排他的实例研究", 4, 4, 4, 4, 4, "以实例立题"),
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
    with open(f"{BASE}/V67-ch10b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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