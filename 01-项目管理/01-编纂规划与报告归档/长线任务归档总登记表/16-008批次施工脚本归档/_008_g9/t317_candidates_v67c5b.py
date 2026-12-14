"""008-9 T317 标题五候选（V67 第 5 章 5.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C5b"

DATA = [
    ("V67.5.2.1", [
        ("技术内容优先、拒商业推销的征稿", 5, 5, 4, 4, 4, "取向判断明确"),
        ("草根会议的技术偏向", 5, 4, 4, 4, 4, "以偏向立题"),
        ("推销类提案不受欢迎", 5, 4, 4, 4, 4, "以拒斥立题"),
        ("征稿文本的原文", 4, 5, 4, 4, 4, "以原文立题"),
        ("提案评审的标准", 4, 4, 4, 4, 4, "以标准立题"),
    ]),
    ("V67.5.2.2", [
        ("教程两日与会议两日的分段", 5, 4, 4, 4, 4, "四日结构明确"),
        ("教程与正式会议的分段", 5, 4, 4, 4, 3, "以分段立题"),
        ("议程结构的逐年稳定", 5, 4, 4, 4, 3, "以稳定立题"),
        ("各届日程对照", 4, 5, 4, 4, 3, "以对照立题"),
        ("分段调整的记录", 4, 3, 4, 3, 4, "以记录立题"),
    ]),
    ("V67.5.2.3", [
        ("讲者免注册费与差旅资助", 5, 4, 4, 4, 4, "两项待遇明确"),
        ("讲者免费与差旅资助", 5, 4, 4, 4, 3, "以待遇立题"),
        ("资助政策的具体条款", 4, 4, 4, 4, 4, "以条款立题"),
        ("经费来源与规模", 4, 4, 4, 4, 4, "以规模立题"),
        ("受助者范围", 4, 3, 4, 3, 4, "以范围立题"),
    ]),
    ("V67.5.2.4", [
        ("自带电脑录制、讲台机不参与", 5, 5, 4, 4, 4, "两项约定明确"),
        ("演讲录制的条件约定", 5, 4, 4, 4, 4, "以约定立题"),
        ("录制设备的规定", 5, 4, 4, 4, 4, "以规定立题"),
        ("录制与发布流程", 4, 4, 4, 4, 4, "以流程立题"),
        ("视频存档的去处", 4, 4, 4, 4, 4, "以去处立题"),
    ]),
    ("V67.5.2.5", [
        ("议程作为 BSD 社群名册的评价", 5, 4, 4, 4, 4, "判断明确"),
        ("议程档次的同侪评价", 5, 4, 4, 4, 3, "以评价立题"),
        ("讲者覆盖各项目的分布", 5, 4, 4, 4, 3, "以分布立题"),
        ("项目覆盖统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("档次评价的证据", 4, 3, 4, 3, 4, "以证据立题"),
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
    with open(f"{BASE}/V67-ch5b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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