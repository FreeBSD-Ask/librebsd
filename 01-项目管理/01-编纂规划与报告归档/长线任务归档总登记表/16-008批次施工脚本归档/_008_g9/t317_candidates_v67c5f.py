"""008-9 T317 标题五候选（V67 第 5 章 5.6，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C5f"

DATA = [
    ("V67.5.6.1", [
        ("开发者峰会的 bhyvecon 专场", 5, 5, 4, 4, 4, "专名与设置明确"),
        ("bhyvecon 的专场设置", 5, 4, 4, 4, 4, "以专场立题"),
        ("虚拟化议题的集中发布", 5, 4, 4, 4, 4, "以集中立题"),
        ("专场议程清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("bhyvecon 历届沿革", 4, 4, 4, 4, 4, "以沿革立题"),
    ]),
    ("V67.5.6.2", [
        ("首发标记缺位与无一手依据", 5, 5, 4, 5, 4, "缺位与限度可核"),
        ("首发次序的议程标记缺位", 5, 4, 4, 4, 4, "以缺位立题"),
        ("开发者峰会首发之说无一手", 5, 5, 4, 4, 4, "以无一手立题"),
        ("2024 征稿页的流程范围", 5, 4, 4, 4, 4, "以流程立题"),
        ("两届议程的查核记录", 4, 5, 4, 4, 4, "以查核立题"),
    ]),
    ("V67.5.6.3", [
        ("ARM64 等平台议题的议程进入", 5, 5, 4, 4, 4, "平台与过程明确"),
        ("硬件平台议题的进入", 5, 4, 4, 4, 4, "以进入立题"),
        ("平台议题的清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("讲者与平台归属", 4, 4, 4, 4, 4, "以归属立题"),
        ("平台讨论的热度", 4, 3, 4, 3, 4, "以热度立题"),
    ]),
    ("V67.5.6.4", [
        ("首发之后以提交记录检验进度", 5, 4, 4, 4, 4, "方法与判断明确"),
        ("首发与后续实现的衔接", 5, 4, 4, 4, 3, "以衔接立题"),
        ("演讲不是终点的史学态度", 5, 4, 4, 4, 3, "以态度立题"),
        ("提交记录与演讲的对照", 4, 5, 4, 4, 3, "以对照立题"),
        ("实现进度的度量", 4, 4, 4, 4, 4, "以度量立题"),
    ]),
    ("V67.5.6.5", [
        ("录像与幻灯片复核的首发场景", 5, 4, 4, 4, 4, "两项材料明确"),
        ("会议场景的可复现性", 5, 4, 4, 4, 3, "以复现立题"),
        ("逐场定位的方法", 4, 4, 4, 4, 4, "以方法立题"),
        ("材料残缺的场次", 4, 3, 4, 3, 4, "以残缺立题"),
        ("复核者的角色", 4, 4, 4, 4, 4, "以角色立题"),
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
    with open(f"{BASE}/V67-ch5f.tsv", "w", encoding="utf-8", newline="\n") as fh:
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