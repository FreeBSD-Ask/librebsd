"""008-9 T317 标题五候选（V67 第 3 章 3.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C3d"

DATA = [
    ("V67.3.4.1", [
        ("2013 年马耳他圣朱利安 Hilton 会场", 5, 5, 5, 5, 4, "年份、地点与场馆可核"),
        ("马耳他届次的会场记录", 5, 4, 4, 4, 4, "以会场立题"),
        ("会场可定位的证据", 5, 4, 4, 4, 4, "以证据立题"),
        ("会场档案的出处", 4, 5, 4, 4, 4, "以出处立题"),
        ("选址与规模的对应", 4, 4, 4, 4, 4, "以对应立题"),
    ]),
    ("V67.3.4.2", [
        ("按届编次中的 2003 缺届与 2020 停办", 5, 5, 5, 4, 4, "两断点与编次可核"),
        ("年会届次编序与序列断点", 5, 4, 4, 4, 4, "以断点立题"),
        ("参会者笔记的排列依据", 4, 4, 4, 4, 4, "以依据立题"),
        ("届次与年份的对照表", 4, 5, 4, 4, 4, "以对照表立题"),
        ("断点成因的说明", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.3.4.3", [
        ("共同体记录与官方议程的内容落差", 5, 5, 4, 4, 4, "两类记录明确"),
        ("参会者记录与官方议程的落差", 5, 4, 4, 4, 4, "以落差立题"),
        ("走廊与社交的侧重", 5, 4, 4, 4, 4, "以侧重立题"),
        ("官方议程的场次与讲题", 4, 4, 4, 4, 4, "以场次立题"),
        ("两类记录的互补", 4, 4, 4, 4, 4, "以互补立题"),
    ]),
    ("V67.3.4.4", [
        ("小会场带来的人际密度", 5, 4, 4, 4, 4, "规模与效果明确"),
        ("小规模会场的人际密度", 5, 4, 4, 4, 3, "以密度立题"),
        ("逐个接触讲者的机会", 5, 4, 4, 4, 3, "以机会立题"),
        ("规模的历年变化", 4, 5, 4, 4, 3, "以变化立题"),
        ("交往形式的比较", 4, 4, 4, 4, 4, "以比较立题"),
    ]),
    ("V67.3.4.5", [
        ("自述材料补情境而不定年代", 5, 5, 4, 4, 4, "用途边界明确"),
        ("自述材料的引用尺度", 5, 4, 4, 4, 4, "以尺度立题"),
        ("氛围记述与事实核定的分工", 5, 4, 4, 4, 4, "以分工立题"),
        ("自述的来源与作者", 4, 5, 4, 4, 4, "以作者立题"),
        ("引用规范的说明", 4, 3, 4, 3, 4, "以规范立题"),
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
    with open(f"{BASE}/V67-ch3d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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