"""008-9 T317 标题五候选（V70 第 1 章 1.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V70C1b"

DATA = [
    ("V70.1.2.1", [
        ("家族树作为分离聚合的判据", 5, 4, 4, 4, 4, "判据判断明确"),
        ("官方家族树的时序图", 5, 4, 4, 4, 3, "以家族树立题"),
        ("可逐条核对的模型来源", 5, 4, 4, 4, 3, "以核对立题"),
        ("家族树版本与出处", 4, 5, 4, 4, 3, "以出处立题"),
        ("图式表达的限度", 4, 3, 4, 3, 4, "以限度立题"),
    ]),
    ("V70.1.2.2", [
        ("共同上游确定的派生次序", 5, 4, 4, 4, 4, "界定方法明确"),
        ("分离与聚合的同一把尺", 5, 4, 4, 4, 3, "以尺子立题"),
        ("界定的操作步骤", 4, 4, 4, 4, 4, "以步骤立题"),
        ("派生次序的图示", 4, 4, 4, 4, 4, "以图示立题"),
        ("口径不一致的案例", 4, 3, 4, 3, 4, "以案例立题"),
    ]),
    ("V70.1.2.3", [
        ("落到版本与月份的分叉时点", 5, 5, 4, 4, 4, "证据要求明确"),
        ("分叉时点的可考证据", 5, 4, 4, 4, 4, "以证据立题"),
        ("叙述与可核时点的区别", 5, 4, 4, 4, 4, "以区别立题"),
        ("版本与月份对照表", 4, 5, 4, 4, 4, "以对照表立题"),
        ("证据不足的时点标注", 4, 3, 4, 3, 4, "以标注立题"),
    ]),
    ("V70.1.2.4", [
        ("共用框架整合第三方软件的通道", 5, 4, 4, 4, 4, "通道判断明确"),
        ("四支之间最稳定的取用通道", 5, 4, 4, 4, 3, "以稳定立题"),
        ("框架与软件包的层次", 4, 4, 4, 4, 4, "以层次立题"),
        ("取用案例清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("通道的双向性评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V70.1.2.5", [
        ("反事实设问作为假设性条件句", 5, 5, 4, 4, 4, "方法论判断明确"),
        ("模型推断不得以假设充史", 5, 4, 4, 4, 4, "以纪律立题"),
        ("假设与已发生事实的界线", 5, 4, 4, 4, 4, "以界线立题"),
        ("反事实用例的标注", 4, 4, 4, 4, 4, "以标注立题"),
        ("推断限度的说明", 4, 3, 4, 3, 4, "以说明立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/70/1/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V70.{p[2]}.{p[3]}.{p[4]}"] = tu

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
    with open(f"{BASE}/V70-ch1b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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