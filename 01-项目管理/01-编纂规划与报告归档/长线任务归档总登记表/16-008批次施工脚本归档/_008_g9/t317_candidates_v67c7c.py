"""008-9 T317 标题五候选（V67 第 7 章 7.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C7c"

DATA = [
    ("V67.7.3.1", [
        ("无演讲、由在场者工作决定议程", 5, 5, 4, 4, 4, "形式判断明确"),
        ("无演讲的议程空白", 5, 4, 4, 4, 4, "以空白立题"),
        ("在场者决定议程的机制", 5, 4, 4, 4, 4, "以机制立题"),
        ("工作议程的记录", 4, 5, 4, 4, 4, "以记录立题"),
        ("自发议程的优缺点", 4, 3, 4, 3, 4, "以优缺点立题"),
    ]),
    ("V67.7.3.2", [
        ("无固定日程的自分配时段", 5, 4, 4, 4, 4, "判断明确"),
        ("无固定日程的时段分配", 5, 4, 4, 4, 3, "以分配立题"),
        ("参与者自行分配工作时段", 5, 4, 4, 4, 3, "以自行立题"),
        ("时段安排的实际记录", 4, 5, 4, 4, 3, "以记录立题"),
        ("弹性安排的代价", 4, 3, 4, 3, 4, "以代价立题"),
    ]),
    ("V67.7.3.3", [
        ("写码间隙中形成的技术决策", 5, 4, 4, 4, 4, "判断明确"),
        ("决策在写码间隙发生", 5, 4, 4, 4, 3, "以间隙立题"),
        ("非正式议程的决策职能", 5, 4, 4, 4, 3, "以职能立题"),
        ("决策案例与其记录", 4, 5, 4, 4, 3, "以案例立题"),
        ("正式与非正式议程之别", 4, 4, 4, 4, 4, "以区别立题"),
    ]),
    ("V67.7.3.4", [
        ("会议发表与 hackathon 推进的对照", 5, 4, 4, 4, 4, "两项功能明确"),
        ("与会议的功能对照", 5, 4, 4, 4, 3, "以对照立题"),
        ("未完成项推进的职能", 5, 4, 4, 4, 3, "以推进立题"),
        ("产出形态的比较", 4, 4, 4, 4, 4, "以比较立题"),
        ("两场合的先后衔接", 4, 3, 4, 3, 4, "以衔接立题"),
    ]),
    ("V67.7.3.5", [
        ("无议程的会务成本与弹性", 5, 4, 4, 4, 4, "两项判断明确"),
        ("无议程形式的组织成本", 5, 4, 4, 4, 3, "以成本立题"),
        ("现场弹性的提高", 5, 4, 4, 4, 3, "以弹性立题"),
        ("成本项的分项估计", 4, 4, 4, 4, 4, "以分项立题"),
        ("形式选择的权衡", 4, 3, 4, 3, 4, "以权衡立题"),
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
    with open(f"{BASE}/V67-ch7c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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