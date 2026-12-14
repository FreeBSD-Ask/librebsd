"""008-9 T317 标题五候选（V45 第 12 章，9 小节×5 候选）。"""

BASE = "05-卷册大纲/映射/title-design/title_candidate"
BATCH = "R1b0089V45C12"

DATA = [
    # 12.1 无线驱动
    ("V45.12.1.1", [
        ("逐版追加芯片型号的无线驱动覆盖", 5, 4, 5, 4, 4, "对象与过程明确"),
        ("无线驱动的设备覆盖", 5, 4, 4, 4, 4, "以覆盖立题"),
        ("具体芯片型号的追加", 5, 4, 4, 4, 4, "以型号立题"),
        ("安装内核稳定性的改善", 5, 4, 4, 4, 4, "以稳定性立题"),
        ("驱动与固件的配套", 4, 3, 4, 3, 4, "以配套立题"),
    ]),
    ("V45.12.1.2", [
        ("另取固件作为无线网卡使用前提", 5, 5, 5, 4, 4, "前提判断明确"),
        ("取得固件方可使用", 5, 4, 4, 4, 4, "以固件立题"),
        ("固件获取的渠道与方式", 4, 4, 4, 4, 4, "以渠道立题"),
        ("使用前提的清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("固件缺位的后果", 4, 3, 4, 3, 4, "以后果立题"),
    ]),
    ("V45.12.1.3", [
        ("扩到特定无线控制器的串行转换驱动", 5, 5, 5, 4, 4, "对象与结果明确"),
        ("无线控制器的串行通道", 5, 4, 4, 4, 4, "以通道立题"),
        ("控制台支持的扩展", 5, 4, 4, 4, 4, "以扩展立题"),
        ("串行驱动与控制器型号", 4, 5, 4, 4, 4, "以型号立题"),
        ("控制台配置的用法", 4, 4, 4, 4, 4, "以用法立题"),
    ]),
    # 12.2 不可分发固件
    ("V45.12.2.1", [
        ("只处理不可随系统分发固件的工具", 5, 5, 5, 4, 4, "对象与选择明确"),
        ("不可自由分发者的处置", 5, 4, 4, 4, 4, "以处置立题"),
        ("可分发者已内建的对照", 5, 4, 4, 4, 4, "以对照立题"),
        ("工具职责的界定", 4, 4, 4, 4, 4, "以界定立题"),
        ("两类固件的分流", 4, 4, 4, 4, 4, "以分流立题"),
    ]),
    ("V45.12.2.2", [
        ("厂商拒分发作为固件不随系统发布的直接原因", 5, 5, 5, 4, 4, "因果链明确"),
        ("制造商的发布限制", 5, 4, 4, 4, 4, "以限制立题"),
        ("不能随系统发布的固件清单", 4, 5, 4, 4, 4, "以清单立题"),
        ("厂商政策的文本依据", 4, 5, 4, 4, 4, "以依据立题"),
        ("与厂商交涉的记录", 4, 4, 4, 4, 4, "以记录立题"),
    ]),
    ("V45.12.2.3", [
        ("下载固件的签名核验与外部信任链", 5, 5, 5, 4, 4, "机制与判断明确"),
        ("下载件的签名校验", 5, 4, 4, 4, 4, "以校验立题"),
        ("信任链延伸到外部二进制", 5, 4, 4, 4, 4, "以信任链立题"),
        ("签名验证的实现", 4, 4, 4, 4, 4, "以实现立题"),
        ("密钥来源与轮换", 4, 3, 4, 3, 4, "以轮换立题"),
    ]),
    # 12.3 固件自由
    ("V45.12.3.1", [
        ("长期争取固件自由再分发权", 5, 4, 5, 4, 4, "对象与努力明确"),
        ("自由再分发的长期争取", 5, 4, 4, 4, 4, "以争取立题"),
        ("外部同情与支持的获得", 4, 3, 4, 3, 4, "以支持立题"),
        ("倡议行动的阶段", 4, 4, 4, 4, 4, "以阶段立题"),
        ("公开信件的文本", 4, 5, 4, 4, 4, "以文本立题"),
    ]),
    ("V45.12.3.2", [
        ("固件��由推动者的自由软件奖", 5, 5, 5, 4, 4, "授奖对象与奖项可核"),
        ("固件自由的公开表彰", 5, 4, 4, 4, 4, "以表彰立题"),
        ("工程努力的外部承认", 5, 4, 4, 4, 4, "以承认立题"),
        ("获奖者与年份", 4, 5, 4, 4, 4, "以年份立题"),
        ("奖项的评审说明", 4, 4, 4, 4, 4, "以说明立题"),
    ]),
    ("V45.12.3.3", [
        ("自启动介质加载固件的平台差异", 5, 5, 5, 4, 4, "两类对象与差异明确"),
        ("启动固件的平台差异", 5, 4, 4, 4, 4, "以差异立题"),
        ("可引导介质制作步骤的增多", 5, 4, 4, 4, 4, "以步骤立题"),
        ("固件封装的几种方式", 4, 5, 4, 4, 4, "以方式立题"),
        ("制作流程的对照", 4, 4, 4, 4, 4, "以对照立题"),
    ]),
]


def main():
    import duckdb
    con = duckdb.connect("04-现代研究文献/historical_claims_audit.duckdb", read_only=True)
    rows = con.execute(
        "SELECT target_uid, path FROM target_set WHERE level='subsec' AND status='active' AND path LIKE '/45/12/%'"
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
    with open(f"{BASE}/V45-ch12.tsv", "w", encoding="utf-8", newline="\n") as fh:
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