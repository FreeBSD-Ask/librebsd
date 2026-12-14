"""008-9 T317 标题五候选（V67 第 5 章 5.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C5e"

DATA = [
    ("V67.5.5.1", [
        ("三系可核、DragonFly 未检出的讲者分布", 5, 5, 5, 4, 4, "各项目点名且限度明确"),
        ("讲者项目覆盖的三系分布", 5, 4, 4, 4, 4, "以分布立题"),
        ("四项目全覆待早届档案", 5, 4, 4, 4, 4, "以待档案立题"),
        ("2019 与 2024 议程的项目归属", 5, 5, 4, 4, 4, "两届并列"),
        ("讲者项目的统计口径", 4, 3, 4, 3, 4, "以口径立题"),
    ]),
    ("V67.5.5.2", [
        ("讲者页隶属标注的缺位", 5, 5, 4, 4, 4, "缺位判断明确"),
        ("讲者页不标项目隶属", 5, 4, 4, 4, 4, "以标注立题"),
        ("USENIX BSDCon 2003 名单的跨会议误引", 5, 5, 4, 4, 3, "以误引立题"),
        ("跨项目身份无从核对的限度", 5, 4, 4, 4, 4, "以限度立题"),
        ("可替代的核对路径", 4, 3, 4, 3, 4, "以路径立题"),
    ]),
    ("V67.5.5.3", [
        ("Track 分栏与 indico 分室的两届编排", 5, 5, 5, 4, 4, "两类编排可核"),
        ("议程按 Track 的分栏编排", 5, 4, 4, 4, 4, "以分栏立题"),
        ("未见按项目集中专场的判断", 5, 4, 4, 4, 4, "以判断立题"),
        ("DMS 分室编号的对照", 5, 5, 4, 4, 4, "以编号立题"),
        ("编排方式的演变", 4, 3, 4, 3, 4, "以演变立题"),
    ]),
    ("V67.5.5.4", [
        ("老兵与新人同场的资历跨度", 5, 4, 4, 4, 4, "跨度判断明确"),
        ("讲者资历的跨度区间", 5, 4, 4, 4, 3, "以区间立题"),
        ("资历分布的统计", 4, 4, 4, 4, 4, "以统计立题"),
        ("首次讲者与常任讲者的比例", 4, 3, 4, 3, 4, "以比例立题"),
        ("资历界定的口径", 4, 3, 4, 3, 4, "以口径立题"),
    ]),
    ("V67.5.5.5", [
        ("委员会筛选与构成偏好", 5, 4, 4, 4, 4, "主体与判断明确"),
        ("讲者筛选的组织主体", 5, 4, 4, 4, 3, "以主体立题"),
        ("讲者构成反映的筛选偏好", 5, 4, 4, 4, 3, "以偏好立题"),
        ("筛选流程的说明", 4, 4, 4, 4, 4, "以说明立题"),
        ("偏好的量化检验", 4, 3, 4, 3, 4, "以检验立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/5/%'"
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
    with open(f"{BASE}/V67-ch5e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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