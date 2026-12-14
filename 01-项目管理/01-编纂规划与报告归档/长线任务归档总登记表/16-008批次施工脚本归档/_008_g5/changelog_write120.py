import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b116：V68 7.6.1-7.6.5 skeleton→filled（2026 Capsicumize fts(3)；提交层 L5 直证；7.6 章收口）"
CONTENT = ("008-5 第一百一十四例 T318。7.6 章五节（2026：Capsicumize fts(3)，Capsicum 线 GSoC 末届，本卷所见）：7.6.1「fts(3) 的改写"
           "目标」：提交 e03ed9daeb49 把 fts(3) 内部改 fd-relative（_openat 替换 _open、新增 FTSENT.fts_dirfd、_fstatfs 替换 statfs），"
           "为 fts_openat() 铺路、使 fts(3) 可在 Capsicum capability mode 内遍历。7.6.2「末届项目的实际承担者」：学生 Jitendra Bhati、"
           "导师 Alan Somers（提交“Reviewed by: asomers”印证）；2026 年 11 项之一；末届为本卷所见材料边界。7.6.3「资助标注的提交证据」："
           "提交明标“Sponsored by: Google LLC (GSoC 2026)”（e03ed9daeb49／4bd01d6ae016），为归属三证链第三证（提交标注）实例，"
           "比名单页更硬。7.6.4「能力模式的遍历限制」：path-based operations 在能力模式失败（提交直证），fd-relative 亦解 TOCTOU。"
           "7.6.5「十五年后的问题延续」：2011 应用沙箱化→2026 fts(3) 库改造，对象下探、难点深入（权限拆分→库内按名打开），"
           "间歇但持续。**等级订正**：提交为直接来源，claim 等级由误设 L1 改正 L5（L1 体系义为“仅具相关性的线索”）、纪律串改“以上为"
           "直接来源记载”；wiki 7.6.2 为 L3。两源：ref 11587（提交 e03ed9daeb49，L5，CL-RM-500127）、ref 11588（Wiki 2026，L3，"
           "CL-RM-500128），9 evidence。门禁：补证链本批零 FAIL（第31卷 7.6.4 为他线）、title 47 项 0 FAIL、landing 19 条全 PASS、"
           "块形 5 行合规、V68 skeleton 251→246。")
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-12"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already"); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("retry", repr(e)[:80]); time.sleep(2)