"""008-9 T317 标题五候选（V67 第 11 章 11.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C11a"

DATA = [
    ("V67.11.1.1", [
        ("以笔记与清单存档的峰会", 5, 4, 4, 4, 4, "形态判断明确"),
        ("峰会笔记的载体形态", 5, 4, 4, 4, 3, "以载体立题"),
        ("少有完整论文的说明", 4, 3, 4, 3, 4, "以说明立题"),
        ("笔记与清单的样例", 4, 4, 4, 4, 4, "以样例立题"),
        ("载体分布统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.11.1.2", [
        ("基金会年度峰会的议程与报告", 5, 4, 4, 4, 4, "两类材料明确"),
        ("基金会峰会的年度记录", 5, 4, 4, 4, 3, "以年度立题"),
        ("记录清单与年份", 4, 5, 4, 4, 3, "以清单立题"),
        ("报告体例的说明", 4, 4, 4, 4, 4, "以体例立题"),
        ("历届峰会主题", 4, 3, 4, 3, 4, "以主题立题"),
    ]),
    ("V67.11.1.3", [
        ("峰会资料轻于正式会议的对比", 5, 4, 4, 4, 4, "两项对照明确"),
        ("峰会与正式会议的资料厚薄", 5, 4, 4, 4, 3, "以厚薄立题"),
        ("待办清单为主的取向", 5, 4, 4, 4, 3, "以取向立题"),
        ("资料类型对照表", 4, 5, 4, 4, 3, "以对照表立题"),
        ("厚薄差异的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.11.1.4", [
        ("项目与基金会分担存档", 5, 4, 4, 4, 4, "主体判断明确"),
        ("存档责任的组织分担", 5, 4, 4, 4, 3, "以分担立题"),
        ("无单一责任方的限度", 4, 3, 4, 3, 4, "以限度立题"),
        ("各方存档的范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("存档缺口的清单", 4, 4, 4, 4, 4, "以清单立题"),
    ]),
    ("V67.11.1.5", [
        ("USENIX 无纸化声明的两项原文", 5, 5, 4, 5, 4, "声明原文可核"),
        ("会议资料的无纸化声明", 5, 4, 4, 4, 4, "以声明立题"),
        ("峰会层面纸质讲义的一手缺位", 5, 5, 4, 4, 4, "以缺位立题"),
        ("声明与实际的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("wiki.freebsd.org 反爬阻断", 5, 5, 4, 4, 4, "以阻断立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/11/%'"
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
    with open(f"{BASE}/V67-ch11a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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