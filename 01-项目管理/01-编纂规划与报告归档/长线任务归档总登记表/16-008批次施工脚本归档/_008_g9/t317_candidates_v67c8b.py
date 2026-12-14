"""008-9 T317 标题五候选（V67 第 8 章 8.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C8b"

DATA = [
    ("V67.8.2.1", [
        ("各项目同场报告的议程共席", 5, 4, 4, 4, 4, "机制判断明确"),
        ("跨项目议程的共席", 5, 4, 4, 4, 3, "以共席立题"),
        ("横向联系的形成", 5, 4, 4, 4, 3, "以形成立题"),
        ("同场报告的场次统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("共席议程的编排", 4, 4, 4, 4, 4, "以编排立题"),
    ]),
    ("V67.8.2.2", [
        ("跨项目组合的委员会", 5, 4, 4, 4, 4, "主体与功能明确"),
        ("联合委员会的跨项目组合", 5, 4, 4, 4, 3, "以组合立题"),
        ("项目间协商的场合", 5, 4, 4, 4, 3, "以场合立题"),
        ("委员名单的跨项目分布", 4, 5, 4, 4, 3, "以分布立题"),
        ("协商机制的实际运作", 4, 4, 4, 4, 4, "以运作立题"),
    ]),
    ("V67.8.2.3", [
        ("并址会议的项目代表交接", 5, 4, 4, 4, 4, "判断明确"),
        ("并址会议的项目接口", 5, 4, 4, 4, 3, "以接口立题"),
        ("沟通成本的下降", 5, 4, 4, 4, 3, "以成本立题"),
        ("并址的协作案例", 4, 4, 4, 4, 4, "以案例立题"),
        ("就近交接的机制", 4, 4, 4, 4, 4, "以机制立题"),
    ]),
    ("V67.8.2.4", [
        ("各员仅标单一隶属的署名惯例", 5, 5, 5, 5, 4, "署名实例可核"),
        ("单一隶属的署名惯例", 5, 4, 4, 4, 4, "以惯例立题"),
        ("兼任实例未检得的判断", 5, 4, 4, 4, 4, "以未检得立题"),
        ("三届署名名单的对照", 5, 5, 4, 4, 4, "三届并列"),
        ("隶属标注的格式分析", 4, 4, 4, 4, 4, "以格式立题"),
    ]),
    ("V67.8.2.5", [
        ("走廊交涉承担的项目间联系", 5, 4, 4, 4, 4, "判断明确"),
        ("联系机制的非正式层", 5, 4, 4, 4, 3, "以非正式立题"),
        ("正式议程之外的交流", 5, 4, 4, 4, 3, "以交流立题"),
        ("非正式交流的史料限度", 4, 3, 4, 3, 4, "以限度立题"),
        ("走廊政治的记述", 4, 4, 4, 4, 4, "以记述立题"),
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
    with open(f"{BASE}/V67-ch8b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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