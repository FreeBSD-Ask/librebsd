import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b114：V68 7.4.1-7.4.5 skeleton→filled（2020 基本系统 Capsicum 沙箱化；双导师订正；7.4 章收口）"
CONTENT = ("008-5 第一百一十二例 T318。7.4 章五节（2020：基本系统的 Capsicum 沙箱化，Capsicum 线从应用适配走向发行版基本盘）："
           "7.4.1「基本系统改造的动因」：把基本系统中处理不可信输入、又享有较高权限的基础工具纳入能力模式——syslogd 收网络日志、"
           "traceroute6 解析网络响应、file 读不可信文件、fsck_ffs 操作磁盘；改造边界从“外部应用”移到“系统自带工具”。"
           "7.4.2「基本系统项目的人员组合」：**订正**——真实为双导师 Mariusz Zaborski 与 Mark Johnston（非单导师）；Zaborski 即 2013 年"
           "Capsicum 项目学生（7.3.1），七年后转任导师，Capsicum 线在 GSoC 内完成代际接续；Johnston 为 DTrace 维护者（亦 2022 kinst 导师）。"
           "7.4.3「周报记录的形态特征」：soc-status 逐周报“[GSoC '20 weekly update] Capsicumization of the base system”，"
           "形成连续过程记录，较 2011/2013 只留名单更细。7.4.4「基础工具的改造对象」：traceroute6、fsck_ffs、fsdb、syslogd、file；"
           "入选标准处理不可信输入或持高权限；freebsd-update 与 portsnap 属 2016 年报告通盘愿景，不在此项目清单、须分开。"
           "7.4.5「与服务守护进程的分工」：libcasper 服务扩展（cap_netdb，Ryan Moeller，D24832 自 2020-05 起、2021-06 提交，非 GSoC）"
           "与基础工具改造（GSoC）属两条工作线，互补共撑 Capsicum 化。统一溯源 ref 11582（FreeBSD Wiki SummerOfCode2020Projects，6 项，"
           "D1 落块，L3，CL-RM-500098，官方文档，5 evidence）。门禁：补证链本批零 FAIL（D4 WARN 另计）、title 47 项 0 FAIL、"
           "landing 19 条全 PASS、块形 5 行合规、V68 skeleton 261→256。")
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