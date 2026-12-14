import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b102：V68 5.7.4+5.7.5 skeleton→filled（导师结构并置；长期效果间接判断）"
CONTENT = ("008-5 第一百〇一例 T318。5.7.4「变更后的导师结构」：co-mentor 为制度化副轨，主副并置；2019 项目页 Mentor(s) 多人并列"
           "（ref 10165，EdwardTomaszNapierala and MahdiMokhtari 等原文粘连名）为可见形态；身份不可见、比例不可测。"
           "5.7.5「变更的长期效果评估」：2024 项目页导师列多人并列延续七年（ref 10205，结构延续可见），非提交者比例与托管比例"
           "不可测；Perforce 终局（5.5.3/5.5.4）为转向正确性的反向证据；只作间接判断、不作趋势。门禁：两节零 FAIL、第三十九件"
           "FAIL 0、landing PASS、quote-glyphs 0。V68 skeleton 295→293。")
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
