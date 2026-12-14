import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b107：V68 6.1.2 skeleton→filled（资助主体拆项认定）"
CONTENT = ("008-5 第一百〇五例 T318。6.1.2「移植资助的主体认定」：复用 CL-RM-136865（Birrell 2008-08-31 sparc64，"
           "基金会捐 T1000 集群节点，ROW_MINE 块，L4）。**三笔账**：Cisco 出资雇 Birrell（人力/工期）／基金会捐 T1000（硬件）／"
           "GSoC 经费（Google→学生）不参与；三类证据（当事人自述、机构记录、GSoC 名单反向排除）。“基金会资助”须按项拆开。"
           "**订正** thesis：原“基金会承担人力与工期”与 Cisco 自述冲突。门禁：6.1.2 零 FAIL、quote-glyphs 0。V68 skeleton 287→286。")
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
