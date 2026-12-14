import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b106：V68 6.1.1 skeleton→filled（Cisco 资助 Birrell；非 GSoC 辨析）"
CONTENT = ("008-5 第一百〇四例 T318。6.1.1「Cisco 资助的移植立项」：复用 CL-RM-093223（Birrell 2008-01-12 freebsd-chat"
           "“This work is being funded by Cisco”，ROW_MINE 块，L4）。**辨析**：资助两层——Cisco 资助 Birrell 人力（含 CDDL 隔离"
           "内核模块方案）、基金会捐 T1000 集群硬件（CL-RM-136865 旁证）；移植由受资助资深开发者跨年完成，不占 GSoC 名额，"
           "2008 GSoC 名单无此项目（否定性证据）。**订正** thesis/section_note：原“均由基金会资助”不完整。门禁：6.1.1 零 FAIL、"
           "landing PASS、quote-glyphs 0。V68 skeleton 288→287。")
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
