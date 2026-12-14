"""写 changelog：008-5 T318 填充 b030 V68 11.6.5（声明的效力条文所本）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b030：V68 11.6.5 skeleton→filled（声明的效力条文所本，11.6 章五节收口）"
CONTENT = (
    "008-5 第二十九例 T318。11.6.5「声明的效力条文所本」：**复用 claim CL-RM-494048 免写库**（ref 10147 GSoC 2026 Program Rules，"
    "「criteria for grading Project Submissions…sole discretion」逐字，L3）。**0 信任订正 thesis**：设计预设 rules 前端单页正文不可取，"
    "实测 2026 版 native_text 提取可取回 30 229 字（可取！），仅 2014 历史版无存档不可取；另断言 2014 声明（ref11487＋10126）无 "
    "contract／binding／informational only 类效力表述（负结果坐实）。论效力条文所本在 Google Program Rules（裁量归组织、遴选归主办方），"
    "不在 OpenBSD 声明；声明为组织表态、非法律文书；规则授权与组织自决互相成全；效力在事实、条文在主办方规则。"
    "**坑**：manifest block0 初为单行非逐字（原文 Submissions␠\\n␠that 有行内空格＋换行），改分行「>  that」双空格方 True；"
    "md-bold right_missing_space（**没有**任何）→正则补右空格（须避免误伤闭合，前批 b029 教训）；直角 2 弯化；CJK 1024 补段达 1213。"
    "门禁：V68.11.6.5 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 367→366。11.6 章五节全 filled。"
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