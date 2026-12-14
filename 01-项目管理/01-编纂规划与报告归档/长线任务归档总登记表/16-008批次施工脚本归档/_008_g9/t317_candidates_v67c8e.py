"""008-9 T317 标题五候选（V67 第 8 章 8.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C8e"

DATA = [
    ("V67.8.5.1", [
        ("录像与幻灯片扩散的首发演讲", 5, 4, 4, 4, 4, "载体与范围明确"),
        ("首发演讲的扩散路径", 5, 4, 4, 4, 3, "以扩散立题"),
        ("超出会场范围的传播", 5, 4, 4, 4, 3, "以范围立题"),
        ("录像与幻灯片的出处", 4, 5, 4, 4, 3, "以出处立题"),
        ("二次传播的统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.8.5.2", [
        ("论文发表到实现合入的时滞", 5, 5, 4, 4, 4, "两项时点可测"),
        ("论文到实现的时滞", 5, 4, 4, 4, 4, "以时滞立题"),
        ("时滞的测量方法", 4, 4, 4, 4, 4, "以方法立题"),
        ("个案时滞的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("时滞长的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.8.5.3", [
        ("不经文本中介的当面传授", 5, 4, 4, 4, 4, "判断明确"),
        ("教程环节的当面传授", 5, 4, 4, 4, 3, "以教程立题"),
        ("方法直达与会者的传播", 5, 4, 4, 4, 3, "以直达立题"),
        ("教程材料与口头内容的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("当面传授的不可复制性", 4, 3, 4, 3, 4, "以不可复制立题"),
    ]),
    ("V67.8.5.4", [
        ("会议录公开后的二次引用与教学", 5, 4, 4, 4, 4, "两项用途并提"),
        ("会议录的二次传播", 5, 4, 4, 4, 3, "以二次立题"),
        ("教学使用的证据", 4, 4, 4, 4, 4, "以证据立题"),
        ("引用计数的来源", 4, 5, 4, 4, 3, "以来源立题"),
        ("二次传播的样例", 4, 3, 4, 3, 4, "以样例立题"),
    ]),
    ("V67.8.5.5", [
        ("演讲、论文与代码库三源并存", 5, 4, 4, 4, 4, "三源点名"),
        ("扩散路径的多源并存", 5, 4, 4, 4, 3, "以并存立题"),
        ("非单线扩散的判断", 5, 4, 4, 4, 3, "以判断立题"),
        ("三源之间的时序", 4, 4, 4, 4, 4, "以时序立题"),
        ("多源并存的证据", 4, 3, 4, 3, 4, "以证据立题"),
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
    with open(f"{BASE}/V67-ch8e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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