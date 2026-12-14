import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b109：V68 6.2.1-6.2.5 skeleton→filled（2008 DTrace Toolkit 移植；内核移植者带工具集首年参与）"
CONTENT = ("008-5 第一百〇七例 T318。6.2 章五节（2008：DTrace Toolkit 移植项目，GSoC 内 DTrace 线首年参与，章题 2008—2022 首端）："
           "6.2.1「工具集移植的人员组合」：学生 Liqun Li／导师 John Birrell——工具集移植的导师正是 6.1 内核移植的执行者本人，"
           "形成“内核移植者带工具集移植”的链（内核探针先就位，工具集才有活路）。6.2.2「工具集与内核移植的分别」：内核移植面向框架"
           "本体（探针与 provider），工具集移植面向脚本与命令（DTK 脚本调用探针），前者是后者前提，工具集进度卡在新探针开发上。"
           "6.2.3「项目页记载的完整性」：2008 项目页载项目、学生、导师、自述摘要与末行“未决”栏五样，缺产出与评审记录，"
           "是自述而非验收（呼应 5.8.4 三证判据）。6.2.4「工具集的实际覆盖面」：覆盖面受探针支持面限，先遍历 DTK 脚本命令“少数"
           "直接可用、多数不行”，最终只落 system/uname.d 一个脚本、sar-c.d 尝试未成，一年暑假只够摸清边界。6.2.5「首年参与的"
           "定位描述」：2008 是工具集层在 GSoC 内首参、内核层先行（6.1 非 GSoC），DTrace 线完整脉络＝内核移植（非 GSoC）→工具集首年"
           "参与（2008，GSoC）→2022 指令级 provider 续参（6.3）。统一溯源 ref 11563（FreeBSD 2008 项目页，D1 落块，L3，"
           "CL-RM-500057，官方文档，DTrace/Birrell/Liqun Li/DTK 等专名≥3 源）。门禁：补证链本批零新增 FAIL（全库历史存量 643 另计）、"
           "标题一致性与落地门禁见正文、V68 skeleton 284→279。")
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
