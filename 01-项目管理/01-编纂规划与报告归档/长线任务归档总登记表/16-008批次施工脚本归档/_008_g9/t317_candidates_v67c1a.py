"""008-9 T317 标题五候选（V67 第 1 章 1.1—1.2，10 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C1a"

DATA = [
    # 1.1 USENIX
    ("V67.1.1.1", [
        ("BSD 论文以 USENIX 会议为首发场合", 5, 5, 5, 4, 4, "对象与判断明确"),
        ("BSD 成果在 USENIX 的发表位置", 3, 5, 4, 3, 3, "现题，首发未点"),
        ("学会作为外部发表渠道", 5, 4, 4, 4, 4, "以渠道立题"),
        ("BSD 论文的发表清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("会议与期刊两种渠道", 4, 4, 4, 4, 4, "两种并列"),
    ]),
    ("V67.1.1.2", [
        ("厂商中立原则下 BSD 与商用 UNIX 同场", 5, 5, 5, 4, 4, "原则与结果明确"),
        ("USENIX 的厂商中立约定", 4, 5, 4, 3, 3, "现题，同场未点"),
        ("赞助商与会场不介入议程", 5, 4, 4, 4, 4, "两处机制并列"),
        ("中立原则的文本依据", 4, 5, 4, 4, 4, "以依据立题"),
        ("议程独立性的实例", 4, 4, 4, 4, 4, "以实例立题"),
    ]),
    ("V67.1.1.3", [
        ("1998 年设立的 FREENIX 轨道", 5, 5, 5, 5, 4, "年份、专名与意义可核"),
        ("FREENIX 轨道的开源转向", 5, 4, 4, 4, 4, "以转向立题"),
        ("自由软件项目的专门议程与评审", 5, 4, 4, 4, 4, "两项并列"),
        ("轨道的议程结构", 4, 4, 4, 4, 4, "以结构立题"),
        ("评审通道的规则", 4, 3, 4, 3, 4, "以规则立题"),
    ]),
    ("V67.1.1.4", [
        ("三大 BSD 项目成员进入议程委员会", 5, 5, 5, 5, 4, "年份、三方与机构可核"),
        ("BSD 项目在议程委员会的席位", 5, 4, 4, 4, 4, "以席位立题"),
        ("社区参与议程设定的机制", 5, 4, 4, 4, 4, "以机制立题"),
        ("委员名单与所属项目", 4, 5, 4, 4, 4, "以名单立题"),
        ("议程议题的分布", 4, 4, 4, 4, 4, "以分布立题"),
    ]),
    ("V67.1.1.5", [
        ("按年份与城市轮换的年会惯例", 5, 5, 4, 4, 4, "惯例与对象明确"),
        ("年会的地域轮换惯例", 5, 4, 4, 4, 4, "以轮换立题"),
        ("跟从会员与主办机构的分布", 5, 4, 4, 4, 4, "以分布立题"),
        ("历届会议地点表", 4, 5, 4, 4, 4, "以地点表立题"),
        ("轮换规则的说明", 4, 4, 4, 4, 4, "以说明立题"),
    ]),
    # 1.2 UNIX 用户组
    ("V67.1.2.1", [
        ("1975 年贝尔实验室用户的自发起意", 5, 5, 5, 5, 4, "年份、主体与过程可核"),
        ("UNIX 用户组的自发起点", 5, 4, 4, 4, 4, "以自发起点立题"),
        ("先通讯后章程的顺序", 5, 4, 4, 4, 4, "以顺序立题"),
        ("章程订立的时间线", 4, 5, 4, 4, 4, "以时间线立题"),
        ("无机构授权的起点性质", 4, 4, 4, 4, 4, "以性质立题"),
    ]),
    ("V67.1.2.2", [
        ("首期 UNIX News 37 份的规模", 5, 5, 5, 5, 4, "数字、载体与判断可核"),
        ("创刊号与发行 37 份的规模", 3, 5, 4, 3, 3, "现题，性质未点"),
        ("小型同人网络而非成建制学会", 5, 4, 4, 4, 4, "以性质立题"),
        ("发行量与订阅者统计", 4, 5, 4, 4, 4, "以统计立题"),
        ("通讯形态的演变", 4, 4, 4, 4, 4, "以演变立题"),
    ]),
    ("V67.1.2.3", [
        ("1975 年 6 月纽约聚会的参会规模", 5, 5, 5, 5, 4, "日期、人数与装机点可核"),
        ("纽约会议的参会规模与年份", 3, 5, 4, 3, 3, "现题，原型未点"),
        ("40 余人来自 20 个装机点", 5, 5, 4, 4, 4, "两项数字并列"),
        ("最早物理空间的原型意义", 5, 4, 4, 4, 4, "以原型立题"),
        ("聚会记录与名单", 4, 5, 4, 4, 4, "以记录立题"),
    ]),
    ("V67.1.2.4", [
        ("保持非正式的组织原则", 5, 4, 5, 4, 4, "原则判断明确"),
        ("非正式性作为组织原则", 5, 4, 4, 4, 4, "以原则立题"),
        ("一致主张的达成", 4, 3, 4, 3, 4, "以达成立题"),
        ("原则的具体表现", 4, 4, 4, 4, 4, "以表现立题"),
        ("后来形式的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
    ("V67.1.2.5", [
        ("UNIX News 易名会刊的接续", 5, 5, 5, 4, 4, "两形态与时间可核"),
        ("由 UNIX News 到会刊的接续", 3, 5, 4, 3, 3, "现题，定期未点"),
        ("不定期邮件到定期出版物的转变", 5, 4, 4, 4, 4, "以转变立题"),
        ("刊名变更的年份", 4, 5, 4, 4, 4, "以年份立题"),
        ("编辑机构的调整", 4, 4, 4, 4, 4, "以调整立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/67/1/%'"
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
    with open(f"{BASE}/V67-ch1a.tsv", "w", encoding="utf-8", newline="\n") as fh:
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