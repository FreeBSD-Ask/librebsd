import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b111：V68 7.1.1/7.1.2/7.1.4/7.1.5 skeleton→filled（Capsicum 立项与 GSoC 之辨；7.1 章收口）"
CONTENT = ("008-5 第一百〇九例 T318。7.1 章四节（Capsicum 的立项与 GSoC 参与之辨，本章方法论起点；7.1.3 原已 filled，本批补四节）："
           "7.1.1「立项研究与暑期项目的界限」：Capsicum 本体是 2010 年剑桥大学 USENIX Security 论文（Watson/Anderson/Laurie/Kennaway），"
           "立项研究、集成资助、GSoC 参与分属三序列；2010 年 FreeBSD GSoC 十八项录取名单无 Capsicum（Watson 当年任导师的是 "
           "EfstratiosKaratzas 的“Audit Kernel Events”），否定性证据成立。7.1.2「奖项名目一手的缺项」：资助清单两处不一致——"
           "论文致谢列 Google, Inc／Rothermere Foundation／加拿大 NSERC，设计留痕所记官网（capsicum.io 已停用，重定向 /lander 停放页）"
           "列 Google／FreeBSD Foundation／DARPA；“Google Research Award”奖项名未获一手文献坐实，标存疑；DARPA 在论文中只见于参考文献。"
           "7.1.4「归属辨别的证据链」：三证依次核对——经费来源（基金会公告“Google Open Source Programs Office and the FreeBSD "
           "Foundation jointly sponsored Paweł Jakub Dawidek”，专项资助非 GSoC 配额）、项目页（GSoC 名单）、提交标注（致谢/署名），"
           "三证同向方可归属。7.1.5「误并的风险与后果」：误并将虚增 GSoC 技术贡献、模糊学生与资深开发者分工、误置论文→基金会集成→"
           "FreeBSD 10.0/10.1 基本系统的技术谱系（三重后果为编纂判断）。三源：ref 11565（FreeBSD Foundation 2013-12-17 公告，L3）、"
           "ref 11566（USENIX Security 2010 论文，L1 学术）、ref 11567（FreeBSD Wiki 2010 GSoC 18 项，L3），统一 claim CL-RM-500066，"
           "5 evidence。门禁：补证链本批零新增 FAIL、V68 skeleton 274→270。")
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
