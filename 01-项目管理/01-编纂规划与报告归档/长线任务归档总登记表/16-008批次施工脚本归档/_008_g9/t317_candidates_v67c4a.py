"""008-9 T317 标题五候选（V67 第 4 章 4.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C4a"

DATA = [
    ("V67.4.1.1", [
        ("2004 年 3 月台北中央研究院首届", 5, 5, 5, 5, 4, "时间、地点与机构可核"),
        ("台北首届的时点与场地", 5, 4, 4, 4, 4, "以首届立题"),
        ("亚洲序列的开始", 5, 4, 4, 4, 4, "以开始立题"),
        ("首届的公告文本", 4, 5, 4, 4, 4, "以文本立题"),
        ("场地选择的考量", 4, 3, 4, 3, 4, "以考量立题"),
    ]),
    ("V67.4.1.2", [
        ("USENIX 冠名与后续主办转移", 5, 5, 5, 4, 4, "冠名与转移可核"),
        ("首届冠名与主办转移", 5, 4, 4, 4, 4, "以冠名立题"),
        ("日本与台湾组织的承办", 5, 4, 4, 4, 4, "以承办立题"),
        ("冠名协议的条款", 4, 5, 4, 4, 4, "以条款立题"),
        ("主办转移的年份", 4, 4, 4, 4, 4, "以年份立题"),
    ]),
    ("V67.4.1.3", [
        ("2007 年起东京为主场的序列", 5, 5, 4, 4, 4, "年份与模式可核"),
        ("东京连续序列的形成", 5, 4, 4, 4, 4, "以连续立题"),
        ("主场之变与年度序列", 5, 4, 4, 4, 4, "以主场立题"),
        ("历届城市年表", 4, 5, 4, 4, 4, "以年表立题"),
        ("连续办会的条件", 4, 3, 4, 3, 4, "以条件立题"),
    ]),
    ("V67.4.1.4", [
        ("东亚与东南亚参与者的跨地区覆盖", 5, 4, 4, 4, 4, "地域判断明确"),
        ("亚洲共同体的跨地区参与", 5, 4, 4, 4, 3, "以共同体立题"),
        ("项目代表跨三大 BSD", 5, 4, 4, 4, 3, "以三大项目立题"),
        ("参与者地域统计", 4, 5, 4, 4, 3, "以统计立题"),
        ("项目代表名单", 4, 4, 4, 4, 4, "以名单立题"),
    ]),
    ("V67.4.1.5", [
        ("汇集亚洲最佳技术论文与报告的宗旨", 5, 4, 4, 4, 4, "宗旨判断明确"),
        ("会议宗旨的技术定位", 5, 4, 4, 4, 3, "以定位立题"),
        ("宗旨文本的原文", 4, 5, 4, 4, 3, "以原文立题"),
        ("论文与报告两类议程", 4, 4, 4, 4, 4, "两类并列"),
        ("宗旨与议程的对应", 4, 3, 4, 3, 4, "以对应立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/4/%'"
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
    with open(f"{BASE}/V67-ch4a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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