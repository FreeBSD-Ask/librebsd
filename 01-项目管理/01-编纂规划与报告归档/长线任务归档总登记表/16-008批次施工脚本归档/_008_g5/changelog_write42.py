"""写 changelog：008-5 T318 填充 b037 V68 11.8.2（activities 页年份缺环，订正 thesis）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b037：V68 11.8.2 skeleton→filled（订正 thesis：2014 句在，真缺环在 2016 后）"
CONTENT = (
    "008-5 第三十六例 T318。11.8.2「activities 页的年份缺环」：**0 信任订正 design thesis**——设计判「现版页仅见 2015 句、2014 句缺」，"
    "实测 ref 10063（19 222 字）2014、2015 两句俱在，仅差年份、人数同为 5（claim CL-RM-499720 复用免写库，D1 ref10063#0）。"
    "**订正成因定位**：页内「GSoC」缩写零命中、「Google Summer of Code」全称仅二处——检索词与页面用词错位可伪造缺环，判缺前须先排除此因。"
    "体例分析：页按年分节（2012—2026），每节先记筹款支出再列资助事项，GSoC 仅年度清单一笔；逐年复写模板，可变量只年与人数。"
    "**真缺环**：2016、2017 年份节俱全而均无 GSoC 句；2017 恰为退出之年而本页对退出声明一字未记——本页只记参与、不记缺席与退出，"
    "与 11.7.4 名单缺席同属「零字符」记录形态，故只能坐实参与、不能证明退出时点。限度三：现版非当年版（未取 Wayback）、GSoC 零命中仅限文本层、"
    "「本页未记」≠「未参与或未尝试」。坑：**块头等级/抬头误配**——499720 库内为 academic_work→学术记载 L4（非 official_doc L3），"
    "依库改正块头与纪律串，并同步 supplement 行 source_type；块尾补空行；CJK 1349 一次达线。门禁：V68.11.8.2 零 FAIL、subsection-design PASS 3、"
    "md-bold 0、outline-dup 无本节点。V68 skeleton 361→360。"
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