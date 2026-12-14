"""008-9 T317 标题五候选（V67 第 1 章 1.5—1.6，10 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V67C1c"

DATA = [
    # 1.5 DECUS 与 UNIX 讨论线
    ("V67.1.5.1", [
        ("DECUS 的 UNIX 特别兴趣组与 USENIX 并行办会", 5, 5, 5, 4, 4, "两组织与关系可核"),
        ("DECUS 与 UNIX 讨论线的并置", 5, 4, 4, 4, 4, "以并置立题"),
        ("UNIX 讨论线在两大用户组织间分流", 5, 4, 4, 4, 4, "以分流立题"),
        ("两组织的办会记录", 4, 5, 4, 4, 4, "以记录立题"),
        ("特别兴趣组的活动", 4, 4, 4, 4, 4, "以活动立题"),
    ]),
    ("V67.1.5.2", [
        ("1982 年 DEC 在 USENIX 技术会议发布 UNIX 产品", 5, 5, 5, 5, 4, "年份、主体与场合可核"),
        ("DEC 产品发布会的会场选择", 5, 4, 4, 4, 4, "以会场立题"),
        ("厂商发布与学会会议场合的重叠", 5, 4, 4, 4, 4, "以重叠立题"),
        ("产品发布的档案", 4, 5, 4, 4, 4, "以档案立题"),
        ("会场选择的理由", 4, 3, 4, 3, 4, "以理由立题"),
    ]),
    ("V67.1.5.3", [
        ("会员名册未公开所致的重叠不可核", 5, 5, 4, 4, 4, "限度判断明确"),
        ("两组织成员重叠的不可核", 5, 4, 4, 4, 4, "以不可核立题"),
        ("官网与年表的并列叙述", 4, 4, 4, 4, 4, "以叙述立题"),
        ("两份用户组综述的旁证", 4, 5, 4, 4, 4, "以旁证立题"),
        ("不可核的两说及其证据", 4, 5, 4, 4, 4, "以两说立题"),
    ]),
    ("V67.1.5.4", [
        ("机型轴与操作系统轴的分类原则之别", 5, 5, 5, 4, 4, "两轴判断明确"),
        ("两线分化的技术动因", 5, 4, 4, 4, 4, "以动因立题"),
        ("硬件厂商用户组与 UNIX 用户组", 5, 4, 4, 4, 4, "两组织并列"),
        ("分类原则的比较", 4, 4, 4, 4, 4, "以比较立题"),
        ("议程分流的证据", 4, 4, 4, 4, 4, "以证据立题"),
    ]),
    ("V67.1.5.5", [
        ("合办记载所指的分辨", 5, 5, 5, 5, 4, "方法与对象明确"),
        ("USENIX 与 /usr/group 的联合会议记录", 5, 5, 4, 4, 4, "专名与事例可核"),
        ("1988 年会历的 DECUS 并列表述", 5, 5, 4, 4, 4, "以原文立题"),
        ("同城异址与班车往返", 4, 4, 4, 4, 4, "以细节立题"),
        ("未见两线合办专题的判断", 5, 4, 4, 4, 4, "以判断立题"),
    ]),
    # 1.6 一手史源
    ("V67.1.6.1", [
        ("参会者会后自述作为会议史主源", 5, 5, 4, 4, 4, "来源判断明确"),
        ("参与者自述作为会议史源", 5, 4, 4, 4, 4, "以自述立题"),
        ("自述与会议总结两类文本", 5, 4, 4, 4, 4, "两类并列"),
        ("自述的史料等级", 4, 4, 4, 4, 4, "以等级立题"),
        ("自述的偏差与校正", 4, 3, 4, 3, 4, "以偏差立题"),
    ]),
    ("V67.1.6.2", [
        ("口述所补的走廊交涉", 5, 5, 5, 4, 4, "口述与会议录互补明确"),
        ("口述史与会议记录的互补", 5, 4, 4, 4, 4, "以互补立题"),
        ("两类记录的并置", 5, 4, 4, 4, 4, "以并置立题"),
        ("口述访谈的对象", 4, 5, 4, 4, 4, "以对象立题"),
        ("互补的限度", 4, 3, 4, 3, 4, "以限度立题"),
    ]),
    ("V67.1.6.3", [
        ("经会刊刊布而可引用的会议总结", 5, 5, 5, 4, 4, "载体与转换明确"),
        ("会议总结的刊物化", 5, 4, 4, 4, 4, "以刊物化立题"),
        ("个人观察到公开文本的转换", 5, 4, 4, 4, 4, "以转换立题"),
        ("会刊的卷期索引", 4, 5, 4, 4, 4, "以索引立题"),
        ("总结作者的署名", 4, 4, 4, 4, 4, "以署名立题"),
    ]),
    ("V67.1.6.4", [
        ("联合会议 1230 人的出席数", 5, 5, 5, 5, 4, "数字与来源可核"),
        ("参会人数作为规模指标", 5, 4, 4, 4, 4, "以指标立题"),
        ("一手指标的量化意义", 5, 4, 4, 4, 4, "以量化立题"),
        ("历年出席数序列", 4, 5, 4, 4, 4, "以序列立题"),
        ("注册数与出席数的差别", 4, 4, 4, 4, 4, "以差别立题"),
    ]),
    ("V67.1.6.5", [
        ("会议录公开后的逐条对勘条件", 5, 5, 5, 4, 4, "条件与方法明确"),
        ("会议录公开后的对勘条件", 5, 4, 4, 4, 4, "以对勘立题"),
        ("记忆偏差的校正依据", 5, 4, 4, 4, 4, "以校正立题"),
        ("对勘的具体操作", 4, 4, 4, 4, 4, "以操作立题"),
        ("修正案例的记录", 4, 3, 4, 3, 4, "以记录立题"),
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
    with open(f"{BASE}/V67-ch1c.tsv", "w", encoding="utf-8", newline="\n") as fh:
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