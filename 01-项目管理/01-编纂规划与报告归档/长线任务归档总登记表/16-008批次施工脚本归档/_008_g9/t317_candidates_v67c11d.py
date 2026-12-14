"""008-9 T317 标题五候选（V67 第 11 章 11.4，5 小节×5 候选，V67 收尾）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C11d"

DATA = [
    ("V67.11.4.1", [
        ("早期届次档案的缺环", 5, 4, 4, 4, 4, "缺环判断明确"),
        ("视听材料的尤其缺失", 5, 4, 4, 4, 3, "以视听立题"),
        ("完整性的分项评估", 4, 4, 4, 4, 4, "以分项立题"),
        ("缺环的届次清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("补证的可能路径", 4, 3, 4, 3, 4, "以路径立题"),
    ]),
    ("V67.11.4.2", [
        ("第三方平台托管的下架风险", 5, 4, 4, 4, 4, "风险判断明确"),
        ("托管风险的证据", 4, 3, 4, 3, 4, "以证据立题"),
        ("下架案例的记录", 4, 4, 4, 4, 4, "以案例立题"),
        ("备份策略的建议", 4, 3, 4, 3, 4, "以建议立题"),
        ("平台条款的检视", 4, 4, 4, 4, 4, "以条款立题"),
    ]),
    ("V67.11.4.3", [
        ("旧站停维与链接失效", 5, 4, 4, 4, 4, "两项判断明确"),
        ("失效链接的清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("快照与原址的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("停维年份的考据", 4, 4, 4, 4, 4, "以考据立题"),
        ("重定向的补救", 4, 3, 4, 3, 4, "以补救立题"),
    ]),
    ("V67.11.4.4", [
        ("视听材料用于情境而非年代", 5, 5, 4, 4, 4, "用途判断明确"),
        ("视听材料的引用限度", 5, 4, 4, 4, 4, "以引用立题"),
        ("情境复原的方法", 4, 4, 4, 4, 4, "以方法立题"),
        ("年代判定的替代证据", 4, 4, 4, 4, 4, "以替代立题"),
        ("两类用途的界线", 4, 3, 4, 3, 4, "以界线立题"),
    ]),
    ("V67.11.4.5", [
        ("可访问性与完整性两项口径", 5, 4, 4, 4, 4, "两项指标明确"),
        ("保存状况的评估口径", 5, 4, 4, 4, 3, "以口径立题"),
        ("两项计分的说明", 4, 4, 4, 4, 4, "以计分立题"),
        ("各届评分表", 4, 5, 4, 4, 3, "以评分表立题"),
        ("评估结果的汇总", 4, 3, 4, 3, 4, "以汇总立题"),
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
    with open(f"{BASE}/V67-ch11d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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