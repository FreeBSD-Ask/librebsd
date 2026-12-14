"""008-9 T317 标题五候选（V67 第 5 章 5.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C5c"

DATA = [
    ("V67.5.3.1", [
        ("届次连续计数与 2024 年二十周年", 5, 5, 4, 4, 4, "年份与节点可核"),
        ("届次序列与周年节点", 5, 4, 4, 4, 4, "以节点立题"),
        ("届次编号的连续性", 5, 4, 4, 4, 4, "以连续立题"),
        ("周年活动的记录", 4, 5, 4, 4, 4, "以记录立题"),
        ("届次与年份对照表", 4, 4, 4, 4, 4, "以对照表立题"),
    ]),
    ("V67.5.3.2", [
        ("正式会议前的开发者峰会", 5, 4, 4, 4, 4, "前置安排明确"),
        ("开发者峰会的议题前置", 5, 4, 4, 4, 3, "以前置立题"),
        ("峰会与主会议的分工", 4, 4, 4, 4, 4, "以分工立题"),
        ("峰会形式与规模", 4, 4, 4, 4, 4, "以形式立题"),
        ("技术议程的衔接", 4, 3, 4, 3, 4, "以衔接立题"),
    ]),
    ("V67.5.3.3", [
        ("hacking、系统管理与嵌入式的分轨", 5, 5, 4, 4, 4, "三类轨道点名"),
        ("议题按轨道分栏的方式", 5, 4, 4, 4, 4, "以分轨立题"),
        ("轨道清单与场次", 4, 5, 4, 4, 4, "以清单立题"),
        ("轨道的历年增减", 4, 4, 4, 4, 4, "以增减立题"),
        ("轨道划分的标准", 4, 3, 4, 3, 4, "以标准立题"),
    ]),
    ("V67.5.3.4", [
        ("国别构成记载的缺失与转写册孤证", 5, 5, 4, 5, 4, "缺失与孤证均点明"),
        ("参会者国别构成的记载", 5, 4, 4, 4, 4, "以记载立题"),
        ("BSDTalk EP172 转写册的孤证", 5, 5, 4, 4, 4, "以孤证立题"),
        ("官网首页与公告的查核", 5, 5, 4, 4, 4, "以查核立题"),
        ("一手未得的限度声明", 5, 5, 4, 4, 4, "以声明立题"),
    ]),
    ("V67.5.3.5", [
        ("首页待客措辞与规模之说的无据", 5, 5, 4, 5, 4, "原文与限度可核"),
        ("待客措辞的文本实态", 5, 4, 4, 4, 4, "以措辞立题"),
        ("刻意控制规模之说无一手", 5, 4, 4, 4, 4, "以无一手立题"),
        ("2024／2026 首页原文", 5, 5, 4, 4, 4, "以原文立题"),
        ("欢迎语的修辞分析", 4, 3, 4, 3, 4, "以修辞立题"),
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
    with open(f"{BASE}/V67-ch5c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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