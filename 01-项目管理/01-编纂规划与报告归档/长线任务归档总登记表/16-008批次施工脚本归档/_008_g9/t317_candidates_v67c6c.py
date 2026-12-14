"""008-9 T317 标题五候选（V67 第 6 章 6.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C6c"

DATA = [
    ("V67.6.3.1", [
        ("专有会议收费与 FOSDEM 免费的制度对照", 5, 5, 4, 4, 4, "两方对照明确"),
        ("注册费有无的制度对照", 5, 4, 4, 4, 4, "以制度立题"),
        ("收费与免费的差异", 5, 4, 4, 4, 4, "以差异立题"),
        ("收费模式的经济基础", 4, 4, 4, 4, 4, "以基础立题"),
        ("两种模式的参与门槛", 4, 3, 4, 3, 4, "以门槛立题"),
    ]),
    ("V67.6.3.2", [
        ("志愿者团队与基金会委员会的组织对照", 5, 5, 4, 4, 4, "两主体并列"),
        ("组织主体的志愿与常设", 5, 4, 4, 4, 4, "以主体立题"),
        ("常设机构的决策方式", 4, 4, 4, 4, 4, "以决策立题"),
        ("志愿团队的分工", 4, 4, 4, 4, 4, "以分工立题"),
        ("两主体的成本对照", 4, 3, 4, 3, 4, "以成本立题"),
    ]),
    ("V67.6.3.3", [
        ("社群自组织与议程开放度", 5, 4, 4, 4, 4, "判断明确"),
        ("议程来源的开放程度", 5, 4, 4, 4, 3, "以开放立题"),
        ("开发者室的自组织", 5, 4, 4, 4, 3, "以自组织立题"),
        ("议程提交与筛选流程", 4, 4, 4, 4, 4, "以流程立题"),
        ("开放度的量化", 4, 3, 4, 3, 4, "以量化立题"),
    ]),
    ("V67.6.3.4", [
        ("大集规模与小规模会议的取舍", 5, 4, 4, 4, 4, "取舍判断明确"),
        ("规模与亲近的取舍", 5, 4, 4, 4, 3, "以取舍立题"),
        ("参会规模的两极", 5, 4, 4, 4, 3, "以两极立题"),
        ("亲近度的衡量", 4, 4, 4, 4, 4, "以衡量立题"),
        ("规模效应的两面", 4, 3, 4, 3, 4, "以两面立题"),
    ]),
    ("V67.6.3.5", [
        ("互补而非替代的两种模式", 5, 4, 4, 4, 4, "关系判断明确"),
        ("两种模式的互补关系", 5, 4, 4, 4, 3, "以互补立题"),
        ("议程功能的分工", 5, 4, 4, 4, 3, "以功能立题"),
        ("功能对照表", 4, 5, 4, 4, 3, "以表立题"),
        ("替代论的辨析", 4, 3, 4, 3, 4, "以辨析立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/6/%'"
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
    with open(f"{BASE}/V67-ch6c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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