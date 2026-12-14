"""008-9 T317 标题五候选（V67 第 9 章 9.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C9a"

DATA = [
    ("V67.9.1.1", [
        ("2003 年 BSD 专有会议未办、冲击落在综合会议", 5, 4, 4, 4, 4, "两项判断明确"),
        ("疫情年份的会议序列状况", 5, 4, 4, 4, 3, "以序列立题"),
        ("专有会议创办的时点", 5, 4, 4, 4, 3, "以时点立题"),
        ("综合会议的受影响面", 4, 4, 4, 4, 4, "以影响面立题"),
        ("序列断点的判定", 4, 3, 4, 3, 4, "以判定立题"),
    ]),
    ("V67.9.1.2", [
        ("AsiaBSDCon 首届 2004 与 2003 取消说之误", 5, 5, 4, 4, 4, "史实纠正明确"),
        ("AsiaBSDCon 2003 取消叙事之误", 5, 4, 4, 4, 4, "以纠误立题"),
        ("首届年份的确认", 5, 4, 4, 4, 4, "以确认立题"),
        ("取消说的来源考据", 4, 5, 4, 4, 4, "以考据立题"),
        ("首届公告的原文", 4, 5, 4, 4, 4, "以原文立题"),
    ]),
    ("V67.9.1.3", [
        ("2003 年 BSDCon 与 BSDCon Japan 照常的记载", 5, 5, 4, 4, 4, "两会议可核"),
        ("SARS 年份的会议照常", 5, 4, 4, 4, 4, "以照常立题"),
        ("线上替代之说的存档缺位", 5, 5, 4, 4, 3, "以缺位立题"),
        ("freebsd-advocacy 档的征稿公告", 5, 5, 4, 4, 3, "以档案立题"),
        ("IRC／CVS 记录的不可核", 4, 4, 4, 4, 4, "以不可核立题"),
    ]),
    ("V67.9.1.4", [
        ("BSDCan 2009 与 EuroBSDCon 2009 照常举行", 5, 5, 4, 4, 4, "两会与日程可核"),
        ("流感年份的会期照常", 5, 4, 4, 4, 4, "以照常立题"),
        ("无防疫或远程预案记载", 5, 5, 4, 4, 3, "以无记载立题"),
        ("两会场馆与日期", 4, 5, 4, 4, 4, "以日期立题"),
        ("站点抓取为空的限度", 4, 4, 4, 4, 4, "以限度立题"),
    ]),
    ("V67.9.1.5", [
        ("早期疫情记录稀疏与两类补证", 5, 4, 4, 4, 4, "限度与手段明确"),
        ("早期疫情记录的史料限度", 5, 4, 4, 4, 3, "以限度立题"),
        ("会议公告与邮件列表两类补证", 5, 4, 4, 4, 3, "两类并列"),
        ("稀疏记录的证据评估", 4, 4, 4, 4, 4, "以评估立题"),
        ("补证的可行路径", 4, 3, 4, 3, 4, "以路径立题"),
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
    with open(f"{BASE}/V67-ch9a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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