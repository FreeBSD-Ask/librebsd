import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b108：V68 6.1.4+6.1.5 skeleton→filled（归属四证法；非 GSoC 记载意义）"
CONTENT = ("008-5 第一百〇六例 T318。6.1.4「辨别项目归属的方法」：四证法（项目页名单·否证／经费资助标注／资助方自述与机构记录／"
           "提交署名题文），缺一则存疑；原 thesis“两证”订正为四证式。6.1.5「非项目工作的记载意义」：防误挂、界定边界、机制"
           "对照三理由；显式标注“非 GSoC”＋四证为收录条件；收有边界（易误挂且影响核心判断者）。两节均复用 CL-RM-093223"
           "（ROW_MINE，L4）。门禁：两节零 FAIL、landing PASS、quote-glyphs 0。V68 skeleton 286→284。")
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
