"""写 changelog：008-5 T318 填充 b034 V68 11.7.4（退出机制的有无之别）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b034：V68 11.7.4 skeleton→filled（退出机制有无之别：机制同一、说出不同）"
CONTENT = (
    "008-5 第三十二例 T318。11.7.4「退出机制的有无之别」：**复用 claim CL-RM-496931 免写库**（ref 10147 GSoC 2026 Program Rules，"
    "「Each Organization may submit one (1) Organization Application.」逐字；同源另引「must be added within 7 business days or the "
    "Organization will forfeit all organization stipends」逐字）。**核心发现**：规则全文 withdraw 仅 1 次且主语为组织管理员个人"
    "（七日补位否则没收津贴），通篇无组织退出手续；组织参与为逐年申请制，故退出＝不申请即离场、无手续可办。**三家机制同一、说出不同**："
    "OpenBSD 应问而说（ref 10126 主题行「Re: Why isn't OpenBSD in Google Summer of Code 2017?...」证其为回帖非公告，明示半出偶然），"
    "FreeBSD（ref 10112，11 616 字）与 NetBSD（ref 10115，14 918 字）文本均无 withdraw／no longer／discontinu 类表述（负结果坐实）。"
    "史料学后果：名单只在／不在两态，不在有三种成因（不申请／未获接纳／被除名）不可辨，缺席只能记「该年无记录」。限度三：2026 版规则"
    "非当年文本、「没说」≠「没有决定」、「缺席」依赖名单全备。DOC_MINE ref10147#0 官方文档 L3。坑：规则原文行尾带空格致跨行引文无法逐字，"
    "改单行 operative 子句引用；块尾缺空行致 D2 块形不合规，补尾空行即消。门禁：V68.11.7.4 零 FAIL、subsection-design PASS 3、md-bold 0、"
    "outline-dup 无本节点。V68 skeleton 364→363。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-10"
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