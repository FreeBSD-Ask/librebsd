"""008-9 T317 标题五候选（V67 第 8 章 8.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C8d"

DATA = [
    ("V67.8.4.1", [
        ("展位权益成文条款与招聘之无一手", 5, 5, 4, 5, 4, "原文与判断可核"),
        ("展位权益的成文条款", 5, 4, 4, 4, 4, "以条款立题"),
        ("8 英尺展台、两椅与电源的原文", 5, 5, 4, 4, 4, "以原文立题"),
        ("人才接触功能的无一手", 5, 4, 4, 4, 4, "以无一手立题"),
        ("赞助权益表的条文构成", 4, 4, 4, 4, 4, "以构成立题"),
    ]),
    ("V67.8.4.2", [
        ("讲者兼企业雇员与项目成员", 5, 4, 4, 4, 4, "双重身份明确"),
        ("讲者身份的双重性", 5, 4, 4, 4, 3, "以双重立题"),
        ("双重身份的例证", 4, 5, 4, 4, 3, "以例证立题"),
        ("身份标注的惯例", 4, 4, 4, 4, 4, "以惯例立题"),
        ("两重角色的分工", 4, 3, 4, 3, 4, "以分工立题"),
    ]),
    ("V67.8.4.3", [
        ("BSDCan 2024 征稿 FAQ 的资助条件原文", 5, 5, 4, 5, 4, "原文与两会议可核"),
        ("差旅资助的成文条件", 5, 4, 4, 4, 4, "以条件立题"),
        ("EuroBSDCon 基金会亦设资助", 5, 4, 4, 4, 4, "以两处立题"),
        ("受助者更易被注意之说无据", 5, 4, 4, 4, 4, "以无据立题"),
        ("资助范围的比较", 4, 4, 4, 4, 4, "以比较立题"),
    ]),
    ("V67.8.4.4", [
        ("赞助页仅档位展台致谢、无招聘条文", 5, 5, 4, 4, 4, "条文缺位明确"),
        ("赞助条款的招聘缺位", 5, 4, 4, 4, 4, "以缺位立题"),
        ("声誉背书之说无记录", 5, 4, 4, 4, 4, "以无记录立题"),
        ("赞助页条文清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("档位与权益的对应", 4, 4, 4, 4, 4, "以对应立题"),
    ]),
    ("V67.8.4.5", [
        ("财务报告与讲者简介的静态身份", 5, 5, 4, 4, 4, "载体与判断明确"),
        ("项目与企业身份的署名例证", 5, 4, 4, 4, 4, "以例证立题"),
        ("双向流动时序与比例无一手", 5, 4, 4, 4, 4, "以无一手立题"),
        ("署名格式的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("流动研究的数据缺口", 4, 3, 4, 3, 4, "以缺口立题"),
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
    with open(f"{BASE}/V67-ch8d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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