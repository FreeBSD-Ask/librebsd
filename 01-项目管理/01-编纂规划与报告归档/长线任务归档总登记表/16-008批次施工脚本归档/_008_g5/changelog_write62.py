"""写 changelog：008-5 T318 填充 b057 V68 4.7.2（官方没给遴选导师凭据）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b057：V68 4.7.2 skeleton→filled（官方只定义不设资格；标准下放组织）"
CONTENT = (
    "008-5 第五十六例 T318。4.7.2「官方没给遴选导师凭据」：复用 claim CL-RM-494063（ref 10360，官方文档 L3，D2）＋ref 10148 两处逐字"
    "（“Mentors are people from the community who volunteer to work with a GSoC contributor.”／“Program administrators do not select which proposals are accepted into Google Summer of Code.”）。"
    "**四句立场**：定义导师是谁／不设资格／不介入遴选／要求组织自定并公开准则（标准由组织出，官方只督查有无标准）。**后果**：任免凭组织内部信任（谁熟谁有空谁愿意），"
    "外部无共同基准、学生看不到导师资历。**两难**：知“未必最适任”却给不出判据，遂不下标准（尊重自治抑或承认边界，材料不足分辨）。"
    "限度：只核 2026 版、Agreement 未取、个别组织内部标准未系统收集。门禁：V68.4.7.2 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 341→340。"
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
