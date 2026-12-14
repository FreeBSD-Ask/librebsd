import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b101：V68 5.7.3 skeleton→filled（两项变更共同动因：向更宽社区开放）"
CONTENT = ("008-5 第一百例 T318。5.7.3「两项变更的共同动因」：复用 CL-RM-500042（ref 11557），补 2 条 evidence"
           "（different upstream + both are clear signs）。**论点**：导师非提交者化、外部上游项目、外部仓库三者同源，"
           "报告自评“FreeBSD is growing and adapting to the wider community”；三变更同拆“导师/上游/载体皆须在内部”的闭环假设；"
           "解释层接 5.4.5 缺口函数；托管外移含工具链被迫因素（Perforce 管理问题）。限度：官方自评属修辞、只记一年、"
           "开放代价未及。门禁：5.7.3 零 FAIL、landing PASS、quote-glyphs 0。V68 skeleton 296→295。")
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
