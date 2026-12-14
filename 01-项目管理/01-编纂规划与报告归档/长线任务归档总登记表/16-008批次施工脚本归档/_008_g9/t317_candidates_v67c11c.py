"""008-9 T317 标题五候选（V67 第 11 章 11.3，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C11c"

DATA = [
    ("V67.11.3.1", [
        ("USENIX 2008 起的全面免费", 5, 5, 4, 4, 4, "年份与判断可核"),
        ("USENIX 的全面开放", 5, 4, 4, 4, 4, "以全面立题"),
        ("取用无门槛的说明", 4, 3, 4, 3, 4, "以说明立题"),
        ("开放政策的时间线", 4, 4, 4, 4, 4, "以时间线立题"),
        ("会议录的获取方式", 4, 4, 4, 4, 4, "以方式立题"),
    ]),
    ("V67.11.3.2", [
        ("BSDCan 存档公开但无成文政策", 5, 5, 4, 4, 4, "两项判断明确"),
        ("BSDCan 的实践型开放", 5, 4, 4, 4, 4, "以实践型立题"),
        ("成文政策缺位的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("存档材料的范围", 4, 4, 4, 4, 4, "以范围立题"),
        ("实践型开放的利弊", 4, 3, 4, 3, 4, "以利弊立题"),
    ]),
    ("V67.11.3.3", [
        ("AsiaBSDCon 的整册 PDF 与逐篇 DOI", 5, 5, 4, 4, 4, "两项载体可核"),
        ("AsiaBSDCon 的整册公开", 5, 4, 4, 4, 4, "以整册立题"),
        ("DOI 的逐篇登记", 5, 4, 4, 4, 4, "以 DOI 立题"),
        ("整册文件的版本", 4, 5, 4, 4, 4, "以版本立题"),
        ("可引性评估", 4, 3, 4, 3, 4, "以评估立题"),
    ]),
    ("V67.11.3.4", [
        ("EuroBSDCon 论文缺档而议程视频公开", 5, 5, 4, 4, 4, "三项载体明确"),
        ("EuroBSDCon 论文存档的届次落差", 5, 4, 4, 4, 4, "以落差立题"),
        ("议程与视频的公开", 4, 3, 4, 3, 4, "以公开立题"),
        ("各届资料的对照表", 4, 5, 4, 4, 4, "以对照表立题"),
        ("论文缺档的成因", 4, 3, 4, 3, 4, "以成因立题"),
    ]),
    ("V67.11.3.5", [
        ("四种开放模式的条文与实践分层", 5, 5, 4, 4, 4, "对象与方法明确"),
        ("四种模式的比较", 5, 4, 4, 4, 4, "以比较立题"),
        ("逐项对照的维度", 4, 4, 4, 4, 4, "以维度立题"),
        ("模式对照表", 4, 5, 4, 4, 4, "以表立题"),
        ("条文与实践中层的判据", 4, 3, 4, 3, 4, "以判据立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/11/%'"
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
    with open(f"{BASE}/V67-ch11c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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