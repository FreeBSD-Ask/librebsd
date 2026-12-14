"""008-9 T317 标题五候选（V45 第 1 章 1.10—1.11，8 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C1d"

DATA = [
    # 1.10 安全团队
    ("V45.1.10.1", [
        ("团队首要任务：应对外部报告的漏洞", 5, 5, 5, 4, 4, "对象与判断明确"),
        ("团队应答漏洞的分项", 3, 3, 4, 3, 3, "现题，公告维护未点"),
        ("应对报告而非仅维护公告", 5, 4, 4, 4, 4, "以对比立题"),
        ("漏洞报告的受理渠道", 4, 4, 4, 4, 4, "以渠道立题"),
        ("团队职责的两分", 4, 4, 4, 4, 4, "以两分立题"),
    ]),
    ("V45.1.10.2", [
        ("确认后核定步骤并直改源码", 5, 5, 5, 4, 4, "流程两段明确"),
        ("确认之后的修复步骤", 3, 3, 4, 3, 3, "现题，直改未点"),
        ("团队核定与源码更新", 5, 4, 4, 4, 4, "以核定立题"),
        ("修复步骤的核定记录", 4, 5, 4, 4, 4, "以记录立题"),
        ("确认到入库的时线", 4, 4, 4, 4, 4, "以时线立题"),
    ]),
    ("V45.1.10.3", [
        ("公告作为已验证且补丁入库的凭证", 5, 5, 5, 5, 4, "两项验证含义可核"),
        ("公告所附的验证含义", 3, 3, 4, 3, 3, "现题，凭证未点"),
        ("验证含义的两项内容", 5, 4, 4, 4, 4, "两项并列"),
        ("凭证意义的解读", 4, 3, 4, 3, 4, "以解读立题"),
        ("公告文本的措辞分析", 4, 5, 4, 4, 4, "以措辞立题"),
    ]),
    ("V45.1.10.4", [
        ("安全团队与包维护者共维的信息库", 5, 5, 5, 4, 4, "两主体与对象明确"),
        ("缺陷库的共同维护", 3, 3, 4, 3, 3, "现题，署名未点"),
        ("个人署名不显的制度成因", 5, 4, 4, 4, 4, "以成因立题"),
        ("信息库的条���结构", 4, 5, 4, 4, 4, "以结构立题"),
        ("两方职责的分界", 4, 4, 4, 4, 4, "以分界立题"),
    ]),
    # 1.11 内核自防护
    ("V45.1.11.1", [
        ("以缺陷寿命极长为前提的内核自防护", 5, 5, 5, 4, 4, "前提与主张明确"),
        ("内核缺陷的长周期前提", 3, 3, 4, 3, 3, "现题，设计防御未点"),
        ("设计层面防御的主张", 5, 4, 4, 4, 4, "以主张立题"),
        ("缺陷寿命的分布证据", 4, 4, 4, 4, 4, "以证据立题"),
        ("自防护与巡修的路线之别", 4, 4, 4, 4, 4, "以路线立题"),
    ]),
    ("V45.1.11.2", [
        ("静态与动态检查器的分工及起点定位", 5, 5, 5, 4, 4, "两项工具与判断可核"),
        ("检查工具的动静两路", 3, 3, 4, 3, 3, "现题，起点未点"),
        ("工具分工仍为防护起点", 5, 4, 4, 4, 4, "以起点立题"),
        ("静态与动态的互补", 4, 4, 4, 4, 4, "以互补立题"),
        ("检查工具的覆盖统计", 4, 5, 4, 4, 4, "以统计立题"),
    ]),
    ("V45.1.11.3", [
        ("运行期生效、拦未知缺陷的防护特性", 5, 5, 5, 4, 4, "机制与目的明确"),
        ("运行时防护的主动性", 3, 3, 4, 3, 3, "现题，拦截未点"),
        ("拦未知缺陷而非仅查找", 5, 4, 4, 4, 4, "以对比立题"),
        ("运行期机制的清单", 4, 4, 4, 4, 4, "以清单立题"),
        ("误报与性能代价", 4, 4, 4, 4, 4, "以代价立题"),
    ]),
    ("V45.1.11.4", [
        ("内核支撑的用户态防护与自防护的分列", 5, 5, 5, 4, 4, "两类路线并列"),
        ("内核支撑的用户态防护", 3, 3, 4, 3, 3, "现题，分列未点"),
        ("访问控制一类机制的归属", 5, 4, 4, 4, 4, "以归属立题"),
        ("两类路线的对照", 4, 4, 4, 4, 4, "以对照立题"),
        ("机制举例：访问控制", 4, 4, 4, 4, 4, "以举例立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/45/1/%'"
    ).fetchall()
    con.close()
    uid = {}
    for tu, path in rows:
        p = path.split("/")
        uid[f"V45.{p[2]}.{p[3]}.{p[4]}"] = tu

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
    with open(f"{BASE}/V45-ch1d.tsv", "w", encoding="utf-8", newline="\n") as fh:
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