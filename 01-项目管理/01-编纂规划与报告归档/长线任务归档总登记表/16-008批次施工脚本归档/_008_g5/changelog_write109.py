import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 订正 b105：V68 5.5.5 补 2008 申请数例外（21/100+，ROW_MINE 新块）"
CONTENT = ("008-5 第一百〇三例 T318（订正）。查第 6 章 DTrace 材料时，在 freebsd-chat 2008-04-22 Stokely 欢迎帖中发现"
           "“funding 21 of our Summer of Code applicants (out of over 100 applications)”——5.5.5（b096/b097）称“2005 为唯一"
           "申请数例外”不全，故再订正：申请数例外至少两处（2005 19/350+、2008 21/100+）；新建 claim CL-RM-500048"
           "（ROW_MINE freebsd-chat.messages.893840，L4，含换行 quote 逐字）＋5.5.5 追加 ROW_MINE 块；thesis/section_note/正文"
           "五处/结论同步；supplement note 更新。门禁：5.5.5 零 FAIL、第三十九件 FAIL 0、landing PASS、quote-glyphs 0。"
           "教训：同一事实可能在别的章的检索中再次出现，订正须留余地（“至少两处”而非“唯一”）。")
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
