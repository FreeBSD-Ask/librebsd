import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b112：V68 7.2.2/7.2.3/7.2.4/7.2.5 skeleton→filled（2011 Capsicum 应用沙箱化；7.2 章收口）"
CONTENT = ("008-5 第一百一十例 T318。7.2 章四节（2011：Capsicum 沙箱化项目，GSoC 内 Capsicum 线首年；7.2.1 原已 filled）："
           "7.2.2「沙箱化的应用对象」：项目名“Capsicum application adaptation and core libraries”界定范围为用户态应用适配与核心库，"
           "不含内核组件——用框架而非造框架，与 2022 kinst（内核 provider，6.3）成对照。7.2.3「项目与框架的先后」：框架先成形"
           "（2010 USENIX 论文，计划纳入 FreeBSD 9），2011 项目在后做应用适配；导师 Ben Laurie 即 2010 论文合著者（Google UK），"
           "框架研究者转任应用适配项目导师，接力关系可辨。7.2.4「产出进入基本系统的通道」：GSoC 产出走常规评审与提交，无直通例外；"
           "学生 Ilya Bakulin 为当年项目页编辑者（last edited 2011-07-15…by IlyaBakulin），是参与的可核痕迹；框架进 FreeBSD 9"
           "（2011-09）与应用适配的时间/主体不同。7.2.5「首期项目在年表中的序位」：2011 年 17 项录取之一，是 Capsicum 线 GSoC 首年"
           "（2010 研究非 GSoC），前接框架、后启 2013/2020/2026 续接；“首年”以 2010 名单无 Capsicum 为据、2005—2009 未逐届核。"
           "统一溯源 ref 11579（FreeBSD Wiki SummerOfCode2011Projects，17 项，D1 落块，L3，CL-RM-500091，官方文档，4 evidence）。"
           "门禁：补证链本批零新增 FAIL、V68 skeleton 270→266。")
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
