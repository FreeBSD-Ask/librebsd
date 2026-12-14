"""008-9 T317 标题五候选（V67 第 7 章 7.6，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C7f"

DATA = [
    ("V67.7.6.1", [
        ("邀请制成文表述与“非正式决策圈”之无一手", 5, 5, 4, 5, 4, "表述与限度均点明"),
        ("邀请制的成文表述", 5, 4, 4, 4, 4, "以成文立题"),
        ("官网与 openbsd-misc 检索所得", 5, 5, 4, 4, 4, "两处来源并列"),
        ("新人受邀原文的引证", 5, 5, 4, 4, 4, "以原文立题"),
        ("非正式决策圈之说的限度", 5, 4, 4, 4, 4, "以限度立题"),
    ]),
    ("V67.7.6.2", [
        ("会期表现筛选新人的现场机制", 5, 4, 4, 4, 4, "机制判断明确"),
        ("新人筛选的现场机制", 5, 4, 4, 4, 3, "以现场立题"),
        ("受邀新人经表现的筛选", 5, 4, 4, 4, 3, "以表现立题"),
        ("筛选标准的可考范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("观察者与记录", 4, 3, 4, 3, 4, "以观察立题"),
    ]),
    ("V67.7.6.3", [
        ("面对面交流不可完全替代的判断", 5, 4, 4, 4, 4, "判断明确"),
        ("面对面交流的替代难度", 5, 4, 4, 4, 3, "以替代立题"),
        ("同处一室的独立功能", 5, 4, 4, 4, 3, "以功能立题"),
        ("线上线下的功能对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("同室效应的证据", 4, 3, 4, 3, 4, "以证据立题"),
    ]),
    ("V67.7.6.4", [
        ("地方媒体的“精英程序员”报道", 5, 5, 4, 4, 4, "主体与判断可核"),
        ("媒体对封闭集会的呈现", 5, 4, 4, 4, 4, "以呈现立题"),
        ("外部认知的形成", 5, 4, 4, 4, 4, "以认知立题"),
        ("报道原文与出处", 4, 5, 4, 4, 4, "以原文立题"),
        ("媒体框架的分析", 4, 4, 4, 4, 4, "以框架立题"),
    ]),
    ("V67.7.6.5", [
        ("同一机制产生的凝聚与排他", 5, 4, 4, 4, 4, "两面判断明确"),
        ("凝聚与排他的双重后果", 5, 4, 4, 4, 3, "以双重立题"),
        ("两面同源的机制分析", 5, 4, 4, 4, 3, "以机制立题"),
        ("排他性的具体表现", 4, 4, 4, 4, 4, "以表现立题"),
        ("评价上的两难", 4, 3, 4, 3, 4, "以两难立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/7/%'"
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
    with open(f"{BASE}/V67-ch7f.tsv", "w", encoding="utf-8", newline="\n") as fh:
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