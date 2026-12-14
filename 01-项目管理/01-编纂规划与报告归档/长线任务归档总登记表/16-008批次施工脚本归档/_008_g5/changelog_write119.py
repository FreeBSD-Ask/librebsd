import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b115：V68 7.5.1-7.5.5 skeleton→filled（2023 基金会实习与 GSoC 之界，Jake Freeland；7.5 章收口）"
CONTENT = ("008-5 第一百一十三例 T318。7.5 章五节（2023：基金会实习与 GSoC 之界，Capsicum 线序列辨析）：7.5.1「实习出身的归属判定」："
           "Jake Freeland 2023 年的 Capsicum 工作（ktrace 能力违例追踪、syslogd 沙箱化）出自 FreeBSD 基金会夏季实习，非 GSoC——"
           "基金会博文 2023-09-08“the Foundation hired Jake Freeland, a previous GSoC student, to intern”；Jake 2022 年为 GSoC"
           "（“on behalf of the Google Summer of Code initiative”），2023 年转实习生。7.5.2「并入序列的风险所在」：并入 GSoC 将错置"
           "经费（基金会→Google）、年份（凭空一届）、身份（实习生→学生）三项，同源于“把人的连续误当序列的连续”。7.5.3「实习与项目的"
           "经费来源」：经费源为归属第一证——实习“the Foundation hired”vs GSoC Google；两源可分。7.5.4「项目记录断点的年份考订」："
           "2023 是实习年，Capsicum 线 GSoC 序列（2011/2013/2020/2026）在 2020—2026 间出现“无 GSoC 项目”空档，但空档内 2023 有实习工作，"
           "须记“无 GSoC 非无工作”。7.5.5「界线维护的编例作用」：序列交叉须在 subsection_note（如原“A4 存疑 ㉒”）与补证台账逐条留痕，"
           "记明归属/经费源/批次，可推广为参与史通用规程。统一溯源 ref 11584（FreeBSD Foundation 博文《Meet 2023 Summer Intern: "
           "Jake Freeland》，2023-09-08，D1 落块，L3，CL-RM-500117，官方博客，5 evidence）。门禁：补证链本批零 FAIL（第31卷 7.5.5 为他线）、"
           "title 47 项 0 FAIL、landing 19 条全 PASS、块形 5 行合规、V68 skeleton 256→251。")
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