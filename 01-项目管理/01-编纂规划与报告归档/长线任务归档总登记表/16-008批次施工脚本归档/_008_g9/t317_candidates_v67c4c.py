"""008-9 T317 标题五候选（V67 第 4 章 4.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C4c"

DATA = [
    ("V67.4.3.1", [
        ("台北东京逐届轮换的届次城市对照表", 5, 5, 4, 4, 4, "对象与方法明确"),
        ("届次与城市的对照表", 5, 4, 4, 4, 4, "以对照表立题"),
        ("城市轮换的序列", 5, 4, 4, 4, 4, "以轮换立题"),
        ("届次编排的口径", 4, 4, 4, 4, 4, "以口径立题"),
        ("表格编制的来源", 4, 5, 4, 4, 4, "以来源立题"),
    ]),
    ("V67.4.3.2", [
        ("代表与学生两档的注册费率", 5, 5, 4, 4, 4, "两档与指标明确"),
        ("参会规模与注册档位", 5, 4, 4, 4, 4, "以档位立题"),
        ("费率结构间接观察规模", 5, 4, 4, 4, 4, "以间接立题"),
        ("历年费率表", 4, 5, 4, 4, 4, "以费率表立题"),
        ("规模估计的误差", 4, 3, 4, 3, 4, "以误差立题"),
    ]),
    ("V67.4.3.3", [
        ("有贡献学生的免费席位", 5, 5, 4, 4, 4, "机制判断明确"),
        ("学生参与的免费通道", 5, 4, 4, 4, 4, "以通道立题"),
        ("参与门槛的下调", 5, 4, 4, 4, 4, "以下调立题"),
        ("免费席位的条件", 4, 5, 4, 4, 4, "以条件立题"),
        ("学生参与统计", 4, 4, 4, 4, 4, "以统计立题"),
    ]),
    ("V67.4.3.4", [
        ("集中于台日高校与用户组的主办机构", 5, 5, 4, 4, 4, "对象与判断明确"),
        ("主办机构的地区集中", 5, 4, 4, 4, 4, "以集中立题"),
        ("两岸主办机构的清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("合办关系的结构", 4, 4, 4, 4, 4, "以结构立题"),
        ("承办权的轮换", 4, 3, 4, 3, 4, "以轮换立题"),
    ]),
    ("V67.4.3.5", [
        ("随主办地社群漂移的议题重心", 5, 4, 4, 4, 4, "漂移判断明确"),
        ("议题重心的年度漂移", 5, 4, 4, 4, 3, "以漂移立题"),
        ("逐年不完全重合的议题集", 5, 4, 4, 4, 3, "以重合立题"),
        ("议题分类统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("主办地与议题的对应", 4, 4, 4, 4, 4, "以对应立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/4/%'"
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
    with open(f"{BASE}/V67-ch4c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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