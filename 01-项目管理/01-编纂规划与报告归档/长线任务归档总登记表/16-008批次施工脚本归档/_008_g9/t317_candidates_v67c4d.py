"""008-9 T317 标题五候选（V67 第 4 章 4.4，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C4d"

DATA = [
    ("V67.4.4.1", [
        ("KAME 成员入程序委员会与网络专场", 5, 5, 4, 4, 4, "两事实明确"),
        ("KAME 成员的议程参与", 5, 4, 4, 4, 4, "以参与立题"),
        ("网络议题专场的形成", 5, 4, 4, 4, 4, "以专场立题"),
        ("委员会名单与项目归属", 4, 5, 4, 4, 4, "以名单立题"),
        ("KAME 在议程中的位置", 4, 4, 4, 4, 4, "以位置立题"),
    ]),
    ("V67.4.4.2", [
        ("日本 NetBSD 用户组的主办与会务", 5, 5, 5, 4, 4, "主体与两项职责可核"),
        ("日本使用者的组织角色", 5, 4, 4, 4, 4, "以角色立题"),
        ("稳定组织核心的形成", 5, 4, 4, 4, 4, "以核心立题"),
        ("会务流程的说明", 4, 4, 4, 4, 4, "以说明立题"),
        ("组织者的更替", 4, 3, 4, 3, 4, "以更替立题"),
    ]),
    ("V67.4.4.3", [
        ("本地部署经验的专场报告", 5, 4, 4, 4, 4, "对象与安排明确"),
        ("亚洲议题的专场设置", 5, 4, 4, 4, 3, "以专场立题"),
        ("正式议程的进入过程", 5, 4, 4, 4, 3, "以过程立题"),
        ("部署案例的清单", 4, 5, 4, 4, 3, "以清单立题"),
        ("经验报告的作者", 4, 4, 4, 4, 4, "以作者立题"),
    ]),
    ("V67.4.4.4", [
        ("项目代表兼任地区组织者的交叠", 5, 4, 4, 4, 4, "身份交叠明确"),
        ("项目代表与地区代表的交叠", 5, 4, 4, 4, 3, "以交叠立题"),
        ("两种身份的人员重叠", 5, 4, 4, 4, 3, "以重叠立题"),
        ("人员身份对照表", 4, 5, 4, 4, 3, "以对照表立题"),
        ("交叠的利与弊", 4, 3, 4, 3, 4, "以利弊立题"),
    ]),
    ("V67.4.4.5", [
        ("由边缘转入常规席位的亚洲议题", 5, 4, 4, 4, 4, "位置判断明确"),
        ("议程位置的边缘与中心", 5, 4, 4, 4, 3, "以位置立题"),
        ("席位变化的时点", 4, 4, 4, 4, 4, "以时点立题"),
        ("议题排名的历年变化", 4, 5, 4, 4, 3, "以变化立题"),
        ("边缘化的表现形式", 4, 3, 4, 3, 4, "以表现立题"),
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
    with open(f"{BASE}/V67-ch4d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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