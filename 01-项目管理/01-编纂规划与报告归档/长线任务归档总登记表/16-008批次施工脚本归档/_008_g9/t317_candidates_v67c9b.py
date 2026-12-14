"""008-9 T317 标题五候选（V67 第 9 章 9.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C9b"

DATA = [
    ("V67.9.2.1", [
        ("2020 年 BSDCan 全线上与预录演讲", 5, 5, 4, 4, 4, "年份与两项安排可核"),
        ("大流行年份的线上转轨", 5, 4, 4, 4, 4, "以转轨立题"),
        ("预录演讲的利弊", 4, 3, 4, 3, 4, "以利弊立题"),
        ("线上议程的安排", 4, 4, 4, 4, 4, "以安排立题"),
        ("参会规模的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.9.2.2", [
        ("2020 停办、2021 转线上的 EuroBSDCon", 5, 5, 4, 4, 4, "两时点可核"),
        ("EuroBSDCon 2020 的停办", 5, 4, 4, 4, 4, "以停办立题"),
        ("转线上的年份", 5, 4, 4, 4, 4, "以转线上立题"),
        ("停办公告的原文", 4, 5, 4, 4, 4, "以原文立题"),
        ("补偿与退费的处置", 4, 3, 4, 3, 4, "以处置立题"),
    ]),
    ("V67.9.2.3", [
        ("取消与转线上两类应对的分野", 5, 4, 4, 4, 4, "分类判断明确"),
        ("会议取消与转线上的分野", 5, 4, 4, 4, 4, "以分野立题"),
        ("各会议处置的对照表", 5, 5, 4, 4, 4, "以对照表立题"),
        ("决策依据的比较", 4, 4, 4, 4, 4, "以比较立题"),
        ("两类应对的后果", 4, 3, 4, 3, 4, "以后果立题"),
    ]),
    ("V67.9.2.4", [
        ("议程保留与社交压缩的线上会", 5, 4, 4, 4, 4, "两项判断明确"),
        ("线上会的议程保留程度", 5, 4, 4, 4, 3, "以保留立题"),
        ("问答环节的维持", 4, 4, 4, 4, 4, "以问答立题"),
        ("社交环节的替代尝试", 4, 4, 4, 4, 4, "以替代立题"),
        ("线上形式的得失评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V67.9.2.5", [
        ("以公告为主的转轨期记录", 5, 4, 4, 4, 4, "记录形态明确"),
        ("转轨期的记录完整性", 5, 4, 4, 4, 3, "以完整性立题"),
        ("现场细节难复原的限度", 5, 4, 4, 4, 3, "以限度立题"),
        ("公告与现场记录的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("缺口清单", 4, 3, 4, 3, 4, "以清单立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/9/%'"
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
    with open(f"{BASE}/V67-ch9b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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