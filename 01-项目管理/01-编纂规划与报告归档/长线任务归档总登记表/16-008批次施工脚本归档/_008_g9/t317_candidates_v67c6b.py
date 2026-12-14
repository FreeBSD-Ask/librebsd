"""008-9 T317 标题五候选（V67 第 6 章 6.2，5 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C6b"

DATA = [
    ("V67.6.2.1", [
        ("2000 年 OSDEM 起步、次年更名 FOSDEM", 5, 5, 5, 5, 4, "年份、两名称与次序可核"),
        ("OSDEM 的起源与更名", 5, 4, 4, 4, 4, "以起源立题"),
        ("更名年份的确认", 5, 4, 4, 4, 4, "以更名立题"),
        ("名称变更的公告", 4, 5, 4, 4, 4, "以公告立题"),
        ("早期届次的规模", 4, 4, 4, 4, 4, "以规模立题"),
    ]),
    ("V67.6.2.2", [
        ("志愿者组织的两日会议", 5, 4, 4, 4, 4, "组织者与时长明确"),
        ("志愿者组织的运作方式", 5, 4, 4, 4, 3, "以志愿者立题"),
        ("两日会期的安排", 4, 3, 4, 3, 4, "以会期立题"),
        ("志愿者的分工", 4, 4, 4, 4, 4, "以分工立题"),
        ("组织架构说明", 4, 4, 4, 4, 4, "以架构立题"),
    ]),
    ("V67.6.2.3", [
        ("免费参与与捐赠赞助的平衡", 5, 4, 4, 4, 4, "两项判断明确"),
        ("免费参与与赞助平衡", 5, 4, 4, 4, 3, "以平衡立题"),
        ("经费来源结构", 4, 4, 4, 4, 4, "以结构立题"),
        ("赞助层级与权益", 4, 4, 4, 4, 4, "以权益立题"),
        ("免费模式的可持续性", 4, 3, 4, 3, 4, "以可持续立题"),
    ]),
    ("V67.6.2.4", [
        ("五千余人聚于布鲁塞尔自由大学", 5, 5, 4, 4, 4, "数字与地点可核"),
        ("五千人规模的校园会场", 5, 4, 4, 4, 4, "以规模立题"),
        ("校园会场的容纳能力", 4, 3, 4, 3, 4, "以容纳立题"),
        ("历年参会人数", 4, 5, 4, 4, 4, "以人数立题"),
        ("场地与交通安排", 4, 4, 4, 4, 4, "以交通立题"),
    ]),
    ("V67.6.2.5", [
        ("BSD 与 illumos 的开发者室", 5, 5, 4, 4, 4, "对象与形式明确"),
        ("BSD 开发者室的设置", 5, 4, 4, 4, 4, "以设置立题"),
        ("社群自组织的议程", 5, 4, 4, 4, 4, "以自组织立题"),
        ("开发者室议程清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("与主议程的关系", 4, 4, 4, 4, 4, "以关系立题"),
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
    with open(f"{BASE}/V67-ch6b.tsv", "w", encoding="utf-8", newline="\n") as fh:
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