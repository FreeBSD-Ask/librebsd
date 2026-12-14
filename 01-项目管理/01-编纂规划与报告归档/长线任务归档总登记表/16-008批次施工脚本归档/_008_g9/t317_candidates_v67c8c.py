"""008-9 T317 标题五候选（V67 第 8 章 8.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C8c"

DATA = [
    ("V67.8.3.1", [
        ("走廊交谈的旅行记述与决策功能无据", 5, 5, 4, 5, 4, "两类判断可核"),
        ("走廊交谈的旅行记述", 5, 4, 4, 4, 4, "以记述立题"),
        ("2008 DevSummit 笔记的“不作决策”明言", 5, 5, 4, 4, 4, "以明言立题"),
        ("走廊事件与人物摘录", 4, 5, 4, 4, 4, "以摘录立题"),
        ("峰会功能的史料评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V67.8.3.2", [
        ("BoF 对分散意见的收束", 5, 4, 4, 4, 4, "功能判断明确"),
        ("BoF 的议题收束", 5, 4, 4, 4, 3, "以收束立题"),
        ("可执行议题的形成", 5, 4, 4, 4, 3, "以形成立题"),
        ("BoF 议题清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("收束机制的说明", 4, 3, 4, 3, 4, "以说明立题"),
    ]),
    ("V67.8.3.3", [
        ("BSDCan 2024 峰会两日先于正式演讲", 5, 5, 4, 4, 4, "日期与次序可核"),
        ("峰会与议程的先后编排", 5, 4, 4, 4, 4, "以编排立题"),
        ("2026 两项目各办两日峰会", 5, 4, 4, 4, 4, "以两日立题"),
        ("2008 笔记的 Wiki 日程与不作决定", 5, 5, 4, 4, 3, "以原文立题"),
        ("峰会安排的历年对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.8.3.4", [
        ("hackathons 页原文的无议程说明", 5, 5, 4, 4, 4, "原文与限度明确"),
        ("无议程的官方说明", 5, 4, 4, 4, 4, "以官方立题"),
        ("讨论记录缺失列为缺口", 5, 4, 4, 4, 4, "以缺口立题"),
        ("原文逐字引用", 5, 5, 4, 4, 3, "以原文立题"),
        ("全称否定的证据限度", 4, 3, 4, 3, 4, "以限度立题"),
    ]),
    ("V67.8.3.5", [
        ("正式议程与非正式层的分工", 5, 4, 4, 4, 4, "分层判断明确"),
        ("发表与方向的两层职能", 5, 4, 4, 4, 3, "以两层立题"),
        ("分层结构的示意", 4, 4, 4, 4, 4, "以示意立题"),
        ("两层交叉的实例", 4, 4, 4, 4, 4, "以实例立题"),
        ("非正式层的史料困难", 4, 3, 4, 3, 4, "以困难立题"),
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
    with open(f"{BASE}/V67-ch8c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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