import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b103：V68 5.8.1—5.8.5 skeleton→filled（技术线总述与章际分工；旧注订正）"
CONTENT = ("008-5 第一百〇二例 T318。5.8 章五节编排说明组：5.8.1 总述（四技术线点名 DTrace 6／Capsicum 7／bhyve 8／ZFS 9）、"
           "5.8.2 界线（三证齐立专章＋两刀原则）、5.8.3 两线分离（技术纵/组织横，交点专章首节）、5.8.4 判据（提案/提交/评审三证，"
           "缺一不入）、5.8.5 接续（注文双向互标）。**订正**：section_note 旧注“第 16 章及其后”为旧卷序漂移，全部订正为第 6—9 章；"
           "5.8.5 说明章号漂移须同步改。落块五节分别用 ref10205/10165/11557/10205/10162（复用既有 claim）。门禁：5.8.1—5.8.5 零 FAIL、"
           "第三十九件 FAIL 0、landing PASS、quote-glyphs 0。V68 skeleton 293→288。")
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
