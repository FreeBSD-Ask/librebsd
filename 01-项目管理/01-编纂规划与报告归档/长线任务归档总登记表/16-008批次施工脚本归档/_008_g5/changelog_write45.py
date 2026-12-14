"""写 changelog：008-5 T318 填充 b040 V68 11.8.5（缺口标注层级，第 11 章收口）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b040：V68 11.8.5 skeleton→filled（两级缺口标注，第 11 章收口）"
CONTENT = (
    "008-5 第三十九例 T318。11.8.5「缺口标注的层级划分」（第 11 章末节）：**复用 claim CL-RM-499569 免写库**（ref 10147 规则，"
    "「Google will announce the Organizations accepted to the Program on the Program Website.」逐字，D1 ref10147#0，L3）；"
    "另引同源「Google may accept or reject any Organization at its sole discretion.」逐字。**两级**：一级「未获一手」＝有替代记载而缺原件（2014 缺层、2015 缺署名），"
    "可陈事实但须标替代源等级；二级「未获确证」＝无替代或诸源冲突，落〔存疑〕（2016 是否申请、退出决定时点）。**结构性不可知**单列：规则只公布被接受名单且不附理由，"
    "故「为何不在名单」制度不载，须与考据未尽分开。**第三样**：「本批未取全」属待办非缺口（写入存疑则虚增缺口）。**升降不对称**：一级可升二级（替代源被证伪）、"
    "二级升一级须补替代、取消须补一手或负结果，升降凭新证据非行文方便。**书写四段**：事实／等级／缺口范围／已尽之力。分布规律：一级多在层缺与字段缺（什么），"
    "二级多在因果缺（为什么）。限度三：上位依据在考据规则、两级非穷尽、标注不改变真伪。门禁：V68.11.8.5 零 FAIL、subsection-design PASS 3、md-bold 0、outline-dup 无本节点。"
    "V68 skeleton 358→357；**第 11 章全 40 节 filled**。"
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