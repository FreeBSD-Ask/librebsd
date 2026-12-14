"""008-9 T317 标题五候选（V19 第 1 章 1.7，6 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V19C1c"

DATA = [
    ("V19.1.7.1", [
        ("1987 年宣布的 AT&T—Sun 联盟起点", 5, 5, 5, 5, 4, "年份、两方与起点可核"),
        ("AT&T—Sun 联盟始于 1987 年", 3, 5, 4, 3, 3, "现题，文本未点"),
        ("联盟宣布文本作为联盟史起点", 5, 4, 4, 4, 4, "以文本立题"),
        ("宣布公告的原文与日期", 5, 5, 4, 4, 4, "原文可核"),
        ("两公司合作的制度安排", 4, 4, 4, 4, 4, "以安排立题"),
    ]),
    ("V19.1.7.2", [
        ("统一两大分支的联盟目标表述", 5, 5, 5, 4, 4, "目标与出处明确"),
        ("统一两大分支的联盟目标", 3, 3, 4, 3, 3, "现题，表述未点"),
        ("目标在公告与报道中的表述", 5, 5, 4, 4, 4, "两类出处并列"),
        ("统一路线的技术方案", 4, 4, 4, 4, 4, "以方案立题"),
        ("合作范围与例外", 4, 4, 4, 4, 4, "以例外立题"),
    ]),
    ("V19.1.7.3", [
        ("双方结盟动机的不对称分析", 5, 5, 5, 4, 4, "判断与方法明确"),
        ("双方动机并不对称", 3, 3, 4, 3, 3, "现题，分析未点"),
        ("两方动机的分别考据", 5, 4, 4, 4, 4, "两方并列"),
        ("不对称的证据与推论", 4, 4, 4, 4, 4, "以推论立题"),
        ("动机的公开陈述与实情", 4, 3, 4, 3, 4, "以对比立题"),
    ]),
    ("V19.1.7.4", [
        ("联盟引发的行业震动与对立组织", 5, 5, 5, 4, 4, "两项后果明确"),
        ("行业震动与对立组织", 3, 3, 4, 3, 3, "现题，记录未点"),
        ("对立组织成立的记录", 5, 5, 4, 4, 4, "以记录立题"),
        ("同期报道中的震动景象", 4, 5, 4, 4, 4, "以报道立题"),
        ("对立阵营的成员与诉求", 4, 4, 4, 4, 4, "以成员立题"),
    ]),
    ("V19.1.7.5", [
        ("同期报道作为联盟叙事的底料", 5, 5, 5, 4, 4, "来源与用法明确"),
        ("同期报道作联盟叙事底料", 3, 3, 4, 3, 3, "现题，分层未点"),
        ("报道立场的分层使用", 5, 5, 4, 4, 4, "以分层立题"),
        ("报道的立场分类", 4, 4, 4, 4, 4, "以分类立题"),
        ("叙事材料的取舍原则", 4, 3, 4, 3, 4, "以原则立题"),
    ]),
    ("V19.1.7.6", [
        ("联盟与次年阵营对立的因果链", 5, 5, 5, 4, 4, "两事件与关系明确"),
        ("联盟与次年阵营对立的因果", 3, 4, 4, 3, 3, "现题，分寸未点"),
        ("因果表述的分寸把握", 5, 4, 4, 4, 4, "以分寸立题"),
        ("次年对立事件的记录", 5, 5, 4, 4, 4, "以记录立题"),
        ("因果推定与平行解释", 4, 3, 4, 3, 4, "以解释立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/19/1/7/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V19.{p[2]}.{p[3]}.{p[4]}"] = tu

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
    with open(f"{BASE}/V19-ch1c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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