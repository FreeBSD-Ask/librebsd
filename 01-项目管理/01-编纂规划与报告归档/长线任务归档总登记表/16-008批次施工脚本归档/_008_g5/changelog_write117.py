import datetime, time, duckdb
DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b113：V68 7.3.1-7.3.5 skeleton→filled（2013 应用 Capsicum 化；订正“浏览器与编译工具链”误记；7.3 章收口）"
CONTENT = ("008-5 第一百一十一例 T318。7.3 章五节（2013：应用 Capsicum 化，Capsicum 线 GSoC 内首次一年两项）：7.3.1「Capsicum 改造的"
           "选点清单」：2013 年 15 项录取中两个 Capsicum 项目——“Write new features for Capsicum”（Mariusz Zaborski／Paweł Jakub "
           "Dawidek）与“Port data compression services and video codecs to Capsicum”（Daniel Peyrolon／Brooks Davis）；应用清单 "
           "bzip2、xz、zip、libavcodec、fetch(1)、rwhod(8)、bsdgrep(1)、wc(1)；操作法“找出程序打开的文件并加以限制”，按攻击面排序"
           "明文未见。7.3.2「浏览器与编译工具链的并置」：**订正**——骨架所记“Chromium 与编译工具链”经核 2013 名单无此项目，真实对象为"
           "数据压缩（bzip2/xz/zip）与视频编解码（libavcodec），并置理由为二者都处理不可信文件、文件访问面可枚举。7.3.3「应用改造的"
           "技术难点」：权限拆分、文件描述符传递（SCM_RIGHTS）、沙箱边界划定，非接口重写（Capsicum 扩展而非取代 POSIX API）。"
           "7.3.4「改造规模的记载状况」：项目页仅学生/提案/导师三栏，无改动文件数/行数/工作量，规模须由提交反推，逐年口径不同；"
           "**修正块来源行反引号位置**（初稿误将批次括入）。7.3.5「与首期项目的方法差异」：2011 单应用适配（Bakulin/Ben Laurie）→"
           "2013 新特性+服务移植（两项目），对象/分工/层次三层更工程化。统一溯源 ref 11581（FreeBSD Wiki SummerOfCode2013Projects，"
           "15 项，D1 落块，L3，CL-RM-500097，官方文档，7 evidence）。门禁：补证链本批零 FAIL（D4 系列共享 URL 为 WARN）、"
           "title 47 项 0 FAIL、landing 19 条全 PASS、块形 5 行合规、V68 skeleton 266→261。")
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
