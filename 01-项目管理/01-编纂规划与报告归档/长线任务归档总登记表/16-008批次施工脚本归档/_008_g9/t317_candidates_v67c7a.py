"""008-9 T317 标题五候选（V67 第 7 章 7.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C7a"

DATA = [
    ("V67.7.1.1", [
        ("1999 年 6 月卡尔加里首届 hackathon", 5, 5, 4, 4, 4, "时地与事件可核"),
        ("首届 hackathon 的时地", 5, 4, 4, 4, 4, "以首届立题"),
        ("首届活动的日程与参加者", 4, 5, 4, 4, 4, "以日程立题"),
        ("选址卡尔加里的缘由", 4, 3, 4, 3, 4, "以缘由立题"),
        ("hackathon 的起源考证", 4, 4, 4, 4, 4, "以考据立题"),
    ]),
    ("V67.7.1.2", [
        ("一词的提出者与固定化", 5, 4, 4, 4, 4, "来源判断明确"),
        ("hackathon 一词的提出", 5, 4, 4, 4, 3, "以提出立题"),
        ("1999 年前后的命名时点", 5, 4, 4, 4, 3, "以时点立题"),
        ("命名者的回忆与文献", 4, 5, 4, 4, 3, "以文献立题"),
        ("称谓传播的路径", 4, 4, 4, 4, 4, "以路径立题"),
    ]),
    ("V67.7.1.3", [
        ("开发者定期汇合的线下节点", 5, 4, 4, 4, 4, "对象与功能明确"),
        ("国际开发网络的线下节点", 5, 4, 4, 4, 3, "以节点立题"),
        ("定期汇合的制度", 4, 4, 4, 4, 4, "以制度立题"),
        ("参加者地域分布", 4, 5, 4, 4, 3, "以分布立题"),
        ("线上与线下协作的关系", 4, 4, 4, 4, 4, "以关系立题"),
    ]),
    ("V67.7.1.4", [
        ("会议发表与 hackathon 写码的分工", 5, 4, 4, 4, 4, "两项功能明确"),
        ("会议与 hackathon 的功能分工", 5, 4, 4, 4, 3, "以分工立题"),
        ("写码与发表的场合之别", 5, 4, 4, 4, 3, "以场合立题"),
        ("产出形态的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("两场合的衔接", 4, 3, 4, 3, 4, "以衔接立题"),
    ]),
    ("V67.7.1.5", [
        ("个人承担多数差旅的成本结构", 5, 4, 4, 4, 4, "判断明确"),
        ("跨国参与的差旅支出", 5, 4, 4, 4, 3, "以支出立题"),
        ("成本落在开发者身上", 5, 4, 4, 4, 3, "以承担立题"),
        ("资助来源的统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("成本对参与面的影响", 4, 3, 4, 3, 4, "以影响立题"),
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
    with open(f"{BASE}/V67-ch7a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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