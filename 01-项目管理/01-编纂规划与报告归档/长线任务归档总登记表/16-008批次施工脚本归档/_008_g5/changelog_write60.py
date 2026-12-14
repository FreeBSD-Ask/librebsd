"""写 changelog：008-5 T318 填充 b055 V68 4.6.5（声明顺带宣示项目自主权）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b055：V68 4.6.5 skeleton→filled（免责背面为自主权；4.6 章收口）"
CONTENT = (
    "008-5 第五十四例 T318。4.6.5「声明顺带宣示项目自主权」（4.6 章收口）：复用 claim CL-RM-499878 免写库；两 `>` 引文逐字"
    "（“we hope to be able to … things that may become useful to the community at large.”／ideas 页地址句）。**自主权四处**：有用性判由项目（may become useful 非必定）／内容自定（ideas 页）／"
    "延续自决（see if，后由 2015 再办、2016 不参与、2017 退出三度兑现）／名额内分配自定（2015 五席五项，ref 10125）。**三句式**：否定句划边界、愿望句留余地、试探句保退路；"
    "口吻层面（I…my usual disclaimer vs 规则无人称条文）亦见独立社团表态。辨误：自主限于内容与去留，不及 Google 的流程与名额。限度：宣示系文本效果非作者明言、may 字解读存歧、11.5 另证。"
    "门禁：V68.4.6.5 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 343→342；**4.6 章五节全 filled**。"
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
