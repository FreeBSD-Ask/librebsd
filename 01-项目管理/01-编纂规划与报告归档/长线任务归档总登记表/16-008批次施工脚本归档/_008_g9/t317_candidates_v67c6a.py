"""008-9 T317 标题五候选（V67 第 6 章 6.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C6a"

DATA = [
    ("V67.6.1.1", [
        ("Langille 组织、Verisign 主赞助的 vBSDCon 2019", 5, 5, 5, 5, 4, "年份、人物与赞助可核"),
        ("vBSDCon 的承办与赞助", 5, 4, 4, 4, 4, "以承办立题"),
        ("地区性技术会议的定位", 5, 4, 4, 4, 4, "以定位立题"),
        ("2019 年议程与主办单位", 4, 5, 4, 4, 4, "以议程立题"),
        ("赞助层级的构成", 4, 4, 4, 4, 4, "以构成立题"),
    ]),
    ("V67.6.1.2", [
        ("2008 年起多地巡游的 MeetBSD", 5, 5, 4, 4, 4, "年份与模式可核"),
        ("MeetBSD 的巡游路径", 5, 4, 4, 4, 4, "以巡游立题"),
        ("未固定单一城市的证据", 5, 4, 4, 4, 4, "以证据立题"),
        ("历届城市年表", 4, 5, 4, 4, 4, "以年表立题"),
        ("巡游制的利弊", 4, 3, 4, 3, 4, "以利弊立题"),
    ]),
    ("V67.6.1.3", [
        ("地区会议与年度主场的分工", 5, 5, 4, 4, 4, "分工判断明确"),
        ("地区会议与年度主场的分工", 3, 4, 4, 3, 3, "现题，未展开"),
        ("局部聚会与全项目议程", 5, 4, 4, 4, 4, "两项职能并列"),
        ("两类会议的对照表", 4, 5, 4, 4, 4, "以对照表立题"),
        ("分工的边界案例", 4, 4, 4, 4, 4, "以案例立题"),
    ]),
    ("V67.6.1.4", [
        ("每年一至两次的 BSD-NL 补充", 5, 4, 4, 4, 4, "频次与作用明确"),
        ("BSD-NL 的补充作用", 5, 4, 4, 4, 3, "以补充立题"),
        ("补足年度会议间隔的功能", 5, 4, 4, 4, 3, "以补足立题"),
        ("BSD-NL 的活动记录", 4, 5, 4, 4, 3, "以记录立题"),
        ("地区组织的运作方式", 4, 4, 4, 4, 4, "以运作立题"),
    ]),
    ("V67.6.1.5", [
        ("区域轮替带来的参与面扩大", 5, 4, 4, 4, 4, "效应判断明确"),
        ("区域轮替的地理效应", 5, 4, 4, 4, 3, "以效应立题"),
        ("新国家与城市的覆盖", 5, 4, 4, 4, 3, "以覆盖立题"),
        ("轮替的城市年表", 4, 5, 4, 4, 3, "以年表立题"),
        ("地域扩展的限度", 4, 3, 4, 3, 4, "以限度立题"),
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
    with open(f"{BASE}/V67-ch6a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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