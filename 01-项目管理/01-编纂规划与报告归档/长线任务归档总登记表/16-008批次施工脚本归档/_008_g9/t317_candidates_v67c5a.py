"""008-9 T317 标题五候选（V67 第 5 章 5.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C5a"

DATA = [
    ("V67.5.1.1", [
        ("2004 年 Langille 发起首届的本地动因", 5, 5, 4, 4, 4, "年份、人物与动因可核"),
        ("渥太华首届的动因", 5, 4, 4, 4, 4, "以动因立题"),
        ("本地办会可行的判断", 5, 4, 4, 4, 4, "以判断立题"),
        ("发起过程的记录", 4, 5, 4, 4, 4, "以记录立题"),
        ("筹备筹备者的名单", 4, 4, 4, 4, 4, "以名单立题"),
    ]),
    ("V67.5.1.2", [
        ("渥太华大学会场与校内公寓", 5, 5, 4, 4, 4, "两处场地可核"),
        ("大学场地与低成本办会", 5, 4, 4, 4, 4, "以低成本立题"),
        ("住宿安排的成本控制", 5, 4, 4, 4, 4, "以成本立题"),
        ("场地协议与费用", 4, 5, 4, 4, 4, "以费用立题"),
        ("参与者的住宿反馈", 4, 3, 4, 3, 4, "以反馈立题"),
    ]),
    ("V67.5.1.3", [
        ("首届 156 人与会", 5, 5, 4, 4, 4, "数字可核"),
        ("首届 156 人的规模", 3, 4, 4, 3, 3, "现题，基线未点"),
        ("规模作为扩张基线", 5, 4, 4, 4, 4, "以基线立题"),
        ("人数的来源与统计口径", 4, 5, 4, 4, 4, "以口径立题"),
        ("后续届次人数对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.5.1.4", [
        ("注册在酒馆开场的社交传统", 5, 5, 4, 4, 4, "地点与次序明确"),
        ("会前酒馆聚会的传统", 5, 4, 4, 4, 4, "以传统立题"),
        ("社交先于议程的安排", 5, 4, 4, 4, 4, "以次序立题"),
        ("酒馆与场地信息", 4, 5, 4, 4, 4, "以地点立题"),
        ("传统的延续与变化", 4, 4, 4, 4, 4, "以变化立题"),
    ]),
    ("V67.5.1.5", [
        ("场地固定与组织成本下降", 5, 4, 4, 4, 4, "判断明确"),
        ("场地固定与组织可持续", 5, 4, 4, 4, 3, "以可持续立题"),
        ("逐年下降的成本趋势", 5, 4, 4, 4, 3, "以趋势立题"),
        ("组织成本的分项", 4, 4, 4, 4, 4, "以分项立题"),
        ("固定场地的利弊", 4, 3, 4, 3, 4, "以利弊立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/5/%'"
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
    with open(f"{BASE}/V67-ch5a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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