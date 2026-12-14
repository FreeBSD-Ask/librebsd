"""写 changelog：008-5 T318 填充 b091 V68 5.4.3（转化率的自述与限度）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b091：V68 5.4.3 skeleton→filled（转化率不可算：三种自述＋四重限度）"
CONTENT = (
    "008-5 第九十例 T318。5.4.3「转化率的自述与限度」：新建 claim CL-RM-499983（ref 10112 项目页“Many of our past GSoC students "
    "have gone on to become FreeBSD developers.”，L3，D1 落块）＋evidence EV-SUP-005900。"
    "**论证**：率＝转化人数÷参与人数；三种自述——定性“不少人”、半定量“至少 9 人”（2008 Stokely，三年）与“至少 33 人”"
    "（2019 BSDCan，全跨度）；分母三口径（2005 年名额 19／资助 18／归档 10），率随之不同。**反向自述**：OpenBSD 2017 退出称"
    "“didn't really see enough return in terms of new developers”，与 FreeBSD“有效通道”判断相反，说明转化是参与价值核心判据。"
    "**四重限度**：分子下界无名单、分母口径不一、年份不对应、自述有动机；结论：自述可作方向性证据，率不可算。"
    "不重复 11.1.5（退出时序）与 5.1.1（名额三口径），仅交叉引用。门禁：V68.5.4.3 零 FAIL、subsection-design PASS、md-bold 0、"
    "quote-glyphs 0、landing L1—L19 PASS。V68 skeleton 306→305。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-11"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already")
            con.close()
            break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close()
        break
    except Exception as e:
        print("retry", repr(e)[:80])
        time.sleep(2)
