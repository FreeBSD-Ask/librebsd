"""008-9 T317 标题五候选（V67 第 6 章 6.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C6d"

DATA = [
    ("V67.6.4.1", [
        ("ApacheCon：基金会的官方全球序列", 5, 5, 4, 4, 4, "主体与序列可核"),
        ("ASF 官方会议序列", 5, 4, 4, 4, 4, "以官方立题"),
        ("官方会议的定义与沿革", 4, 4, 4, 4, 4, "以定义立题"),
        ("历届会议年表", 4, 5, 4, 4, 4, "以年表立题"),
        ("官方序列与社区会议之别", 4, 4, 4, 4, 4, "以区别立题"),
    ]),
    ("V67.6.4.2", [
        ("更名 Community Over Code 与分洲举办", 5, 5, 4, 4, 4, "两项事实可核"),
        ("更名后的洲际分办", 5, 4, 4, 4, 4, "以更名立题"),
        ("分洲举办的布局", 5, 4, 4, 4, 4, "以布局立题"),
        ("更名公告的文本", 4, 5, 4, 4, 4, "以文本立题"),
        ("各洲届次的安排", 4, 4, 4, 4, 4, "以安排立题"),
    ]),
    ("V67.6.4.3", [
        ("厂商中立环境中的项目协作", 5, 4, 4, 4, 4, "判断明确"),
        ("厂商中立的协作环境", 5, 4, 4, 4, 3, "以中立立题"),
        ("基金会的治理角色", 4, 4, 4, 4, 4, "以治理立题"),
        ("赞助商与议程的关系", 4, 4, 4, 4, 4, "以关系立题"),
        ("中立性的制度保证", 4, 3, 4, 3, 4, "以保证立题"),
    ]),
    ("V67.6.4.4", [
        ("以 Apache 项目为中心的议程", 5, 4, 4, 4, 4, "对象判断明确"),
        ("与 BSD 会议的议程区别", 5, 4, 4, 4, 3, "以区别立题"),
        ("BSD 议题的边缘位置", 5, 4, 4, 4, 3, "以位置立题"),
        ("议题分布统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("跨项目议题的比较", 4, 3, 4, 3, 4, "以比较立题"),
    ]),
    ("V67.6.4.5", [
        ("基金会与赞助商共同支撑的资源结构", 5, 4, 4, 4, 4, "结构判断明确"),
        ("基金会办会的资源结构", 4, 4, 4, 4, 4, "以资源立题"),
        ("赞助层级与权益", 4, 4, 4, 4, 4, "以权益立题"),
        ("办会成本的分摊", 4, 4, 4, 4, 4, "以分摊立题"),
        ("资源结构的可持续性", 4, 3, 4, 3, 4, "以可持续立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/6/%'"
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
    with open(f"{BASE}/V67-ch6d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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