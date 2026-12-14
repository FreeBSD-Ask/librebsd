"""008-9 T317 标题五候选（V67 第 8 章 8.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C8a"

DATA = [
    ("V67.8.1.1", [
        ("年会汇集分散各地的维护者", 5, 4, 4, 4, 4, "机制判断明确"),
        ("年度会期的人员汇集", 5, 4, 4, 4, 3, "以汇集立题"),
        ("维护者集中的会场功能", 5, 4, 4, 4, 3, "以功能立题"),
        ("汇集规模与地域", 4, 4, 4, 4, 4, "以规模立题"),
        ("人员流动的统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.8.1.2", [
        ("基金会年度峰会的集结场合", 5, 4, 4, 4, 4, "主体与功能明确"),
        ("开发者峰会的集结场合", 5, 4, 4, 4, 3, "以集结立题"),
        ("决策者与工程师的集中", 5, 4, 4, 4, 3, "以集中立题"),
        ("峰会议程与参与者", 4, 5, 4, 4, 3, "以参与者立题"),
        ("面对面讨论的形式", 4, 4, 4, 4, 4, "以形式立题"),
    ]),
    ("V67.8.1.3", [
        ("并址会议的联合集结", 5, 4, 4, 4, 4, "机制判断明确"),
        ("不同社群的同城同周集结", 5, 4, 4, 4, 3, "以同城立题"),
        ("并址案例与协作", 4, 4, 4, 4, 4, "以案例立题"),
        ("场地共享的安排", 4, 4, 4, 4, 4, "以安排立题"),
        ("社群交叉的收益", 4, 3, 4, 3, 4, "以收益立题"),
    ]),
    ("V67.8.1.4", [
        ("从百人专会到万人大会的量级差", 5, 5, 4, 4, 4, "两端与量级明确"),
        ("集结规模的量级差异", 5, 4, 4, 4, 4, "以差异立题"),
        ("两个数量级的跨度", 5, 4, 4, 4, 4, "以数量级立题"),
        ("规模数据的来源", 4, 5, 4, 4, 4, "以来源立题"),
        ("规模统计的口径", 4, 4, 4, 4, 4, "以口径立题"),
    ]),
    ("V67.8.1.5", [
        ("年度会期与一年三次发布的对齐之无明文", 5, 5, 5, 5, 4, "两类日期与限度可核"),
        ("年会周期与发布节拍", 5, 4, 4, 4, 4, "以节拍立题"),
        ("BSDCan 与 AsiaBSDCon 日期", 5, 5, 4, 4, 4, "两会议并列"),
        ("FreeBSD 三版本发布日", 5, 5, 4, 4, 4, "三版本并列"),
        ("对齐无明文的判断", 5, 4, 4, 4, 4, "以判断立题"),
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
    with open(f"{BASE}/V67-ch8a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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