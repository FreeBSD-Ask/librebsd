"""008-9 T317 标题五候选（V67 第 3 章 3.1，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C3a"

DATA = [
    ("V67.3.1.1", [
        ("2001 年 BSDCon Europe 到次年 EuroBSDCon 的定名", 5, 5, 5, 5, 4, "年份、两名称与时序可核"),
        ("EuroBSDCon 定名的滞后", 5, 4, 4, 4, 4, "以滞后立题"),
        ("首届名称与次年定名的对照", 5, 4, 4, 4, 4, "以对照立题"),
        ("定名的决策记录", 4, 5, 4, 4, 4, "以记录立题"),
        ("名称变更的公告", 4, 4, 4, 4, 4, "以公告立题"),
    ]),
    ("V67.3.1.2", [
        ("面向欧洲用户与开发者的宗旨", 5, 4, 4, 4, 4, "对象与定位明确"),
        ("会议宗旨的欧洲定位", 5, 4, 4, 4, 3, "以定位立题"),
        ("欧洲 BSD 衍生系统用户的聚焦点", 5, 4, 4, 4, 3, "以聚焦立题"),
        ("宗旨文本的原文", 4, 5, 4, 4, 3, "以原文立题"),
        ("欧洲与其他区域会议的分工", 4, 4, 4, 4, 4, "以分工立题"),
    ]),
    ("V67.3.1.3", [
        ("逐年更换举办国的巡游制", 5, 4, 4, 4, 4, "制度判断明确"),
        ("巡游制与举办国轮换", 5, 4, 4, 4, 3, "以轮换立题"),
        ("参与地理向中东欧与北欧扩展", 5, 4, 4, 4, 3, "以扩展立题"),
        ("历届举办城市表", 4, 5, 4, 4, 3, "以城市表立题"),
        ("巡游制的利弊", 4, 3, 4, 3, 4, "以利弊立题"),
    ]),
    ("V67.3.1.4", [
        ("布莱顿 Thistle 到阿姆斯特丹 Mercure 的场馆更替", 5, 5, 5, 5, 4, "两届场馆可核"),
        ("首届场地与后续场馆对照", 5, 4, 4, 4, 4, "以对照立题"),
        ("场馆规模与规模的调整", 5, 4, 4, 4, 4, "以调整立题"),
        ("场馆档案的出处", 4, 5, 4, 4, 4, "以出处立题"),
        ("选址标准的说明", 4, 4, 4, 4, 4, "以标准立题"),
    ]),
    ("V67.3.1.5", [
        ("年度节律与欧洲开发者的固定会面", 5, 4, 4, 4, 4, "节律判断明确"),
        ("共同体聚会的年度节律", 5, 4, 4, 4, 3, "以年度立题"),
        ("议程外交往的稳定化", 5, 4, 4, 4, 3, "以交往立题"),
        ("聚会形式的演变", 4, 4, 4, 4, 4, "以演变立题"),
        ("参与者构成的变化", 4, 3, 4, 3, 4, "以变化立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/3/%'"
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
    with open(f"{BASE}/V67-ch3a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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