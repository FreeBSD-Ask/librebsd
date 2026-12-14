"""写 changelog：008-5 T318 填充 b032 V68 11.7.2（组织身份的差异内容）。动态 id。幂等。"""
import datetime, time
import duckdb
DB="01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY="008-5 T318 填充 b032：V68 11.7.2 skeleton→filled（组织身份差异，项目本体/基金会/基金会代管）"
CONTENT=("008-5 第三十一例 T318。11.7.2「组织身份的差异内容」：**复用 claim CL-RM-499674 免写库**（ref 10115，NetBSD 2018 年 9 席 L4）。"
"三型身份：FreeBSD 项目本体（ref 10112「FreeBSD has participated…」＋基金会仅作参会资助配套）／NetBSD 基金会（ref 10115「slots for The NetBSD Foundation」）／"
"OpenBSD 基金会代管（ref 11487「The OpenBSD Foundation is pleased to announce…」）。4 条 `>` 引文均逐字（分属 11487/10115/10112×2）。"
"论身份异→办收分野异（OpenBSD 法人/项目分离故办收天然分层）；辨「基金会出面≠项目无权」（名义 vs 权限）、「档案记在谁名下」（查档指路）。DOC_MINE ref10115#0 学术记载 L4。"
"**坑**：直角 2 弯化；CJK 964 补两段达 1277；md-bold 左缺空格 3 处，正则修左侧又误伤右侧（`**项目本身 **`），二次正则修正（b029 同类教训重演）。"
"门禁：V68.11.7.2 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 365→364。")
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"); today="2026-12-10"
for attempt in range(6):
    try:
        con=duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone(): print("already"); con.close(); break
        nid=con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo=con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)", [nid,today,eo,SUMMARY,CONTENT,now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone()); con.close(); break
    except Exception as e:
        print("retry", repr(e)[:80]); time.sleep(2)
