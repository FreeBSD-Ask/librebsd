"""008-9 T317 标题五候选（V67 第 10 章 10.5，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C10e"

DATA = [
    ("V67.10.5.1", [
        ("邀请制对核心圈的边界", 5, 4, 4, 4, 4, "对象与判断明确"),
        ("邀请制形成的边界", 5, 4, 4, 4, 3, "以邀请制立题"),
        ("准入机制的分析", 4, 3, 4, 3, 4, "以机制立题"),
        ("受邀者名单与标准", 4, 5, 4, 4, 3, "以标准立题"),
        ("圈内圈外的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.10.5.2", [
        ("导师网络中的代际传递", 5, 4, 4, 4, 4, "机制判断明确"),
        ("代际传递的证据链", 4, 4, 4, 4, 4, "以证据立题"),
        ("师徒关系的名单", 4, 5, 4, 4, 3, "以名单立题"),
        ("传递路径的图", 4, 4, 4, 4, 4, "以图立题"),
        ("传递的限度", 4, 3, 4, 3, 4, "以限度立题"),
    ]),
    ("V67.10.5.3", [
        ("走廊议程的无记录性", 5, 4, 4, 4, 4, "判断明确"),
        ("不可见性的证据限度", 4, 4, 4, 4, 4, "以限度立题"),
        ("外部进入的困难", 4, 3, 4, 3, 4, "以困难立题"),
        ("零星记录的搜集", 4, 4, 4, 4, 4, "以搜集立题"),
        ("可见与不可见的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.10.5.4", [
        ("未受邀者限于公开议程", 5, 4, 4, 4, 4, "位置判断明确"),
        ("闭门讨论的不可进入", 4, 3, 4, 3, 4, "以闭门立题"),
        ("参与层次的划分", 4, 4, 4, 4, 4, "以层次立题"),
        ("公开议程的范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("参与者的统计", 4, 3, 4, 3, 4, "以统计立题"),
    ]),
    ("V67.10.5.5", [
        ("同一机制产生的排他与凝聚", 5, 5, 4, 4, 4, "两面判断明确"),
        ("排他与凝聚的同构", 5, 4, 4, 4, 4, "以同构立题"),
        ("不可分割的两面", 5, 4, 4, 4, 4, "以两面立题"),
        ("机制分析的方法", 4, 4, 4, 4, 4, "以方法立题"),
        ("个案的正反两面", 4, 4, 4, 4, 4, "以个案立题"),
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
    with open(f"{BASE}/V67-ch10e.tsv", "w", encoding="utf-8", newline="\n") as fh:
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