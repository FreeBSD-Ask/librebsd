"""008-9 T317 标题五候选（V67 第 10 章 10.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C10d"

DATA = [
    ("V67.10.4.1", [
        ("英语议程与非英语讲者的劣势", 5, 4, 4, 4, 4, "两项判断明确"),
        ("议程语言的单语现实", 5, 4, 4, 4, 3, "以单语立题"),
        ("非英语讲者的处境", 4, 3, 4, 3, 4, "以处境立题"),
        ("讲者语言分布的统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("多语支持的尝试", 4, 3, 4, 3, 4, "以尝试立题"),
    ]),
    ("V67.10.4.2", [
        ("评审对演讲能力的偏好", 5, 4, 4, 4, 4, "筛选效应明确"),
        ("演讲技巧的筛选效应", 5, 4, 4, 4, 3, "以筛选立题"),
        ("评审标准中的表达��重", 4, 3, 4, 3, 4, "以权重立题"),
        ("提案评审的流程", 4, 4, 4, 4, 4, "以流程立题"),
        ("技巧与内容的权衡", 4, 3, 4, 3, 4, "以权衡立题"),
    ]),
    ("V67.10.4.3", [
        ("地区会议的语言文化缓冲", 5, 4, 4, 4, 4, "判断明确"),
        ("语言缓冲的场合分析", 4, 3, 4, 3, 4, "以场合立题"),
        ("地区会议的角色", 4, 4, 4, 4, 4, "以角色立题"),
        ("缓冲的实际效果", 4, 3, 4, 3, 4, "以效果立题"),
        ("多语环境的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.10.4.4", [
        ("论文与幻灯片作为替代通道", 5, 4, 4, 4, 4, "两项载体明确"),
        ("书面材料的替代作用", 5, 4, 4, 4, 3, "以替代立题"),
        ("口语不足者的参与路径", 4, 3, 4, 3, 4, "以路径立题"),
        ("材料形式的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("替代通道的限度", 4, 3, 4, 3, 4, "以限度立题"),
    ]),
    ("V67.10.4.5", [
        ("门槛经政策才可见化", 5, 5, 4, 4, 4, "判断明确"),
        ("隐性门槛的可见化", 5, 4, 4, 4, 4, "以可见化立题"),
        ("资助与培训政策的作用", 5, 4, 4, 4, 4, "以政策立题"),
        ("政策清单与年份", 4, 5, 4, 4, 4, "以清单立题"),
        ("可见化的机制", 4, 3, 4, 3, 4, "以机制立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/10/%'"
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
    with open(f"{BASE}/V67-ch10d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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