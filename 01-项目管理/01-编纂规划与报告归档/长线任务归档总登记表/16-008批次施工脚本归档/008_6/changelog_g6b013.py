# -*- coding: utf-8 -*-
"""008-6 g6-b013 收口：changelog。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
today = "2026-12-08"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = "008-6 g6-b013：V17 4.1.1／4.1.5 T318 填充（4 claim），学制与学程错位两节转 filled"

content = (
    "同法（822 内切无 U+00AD 跨度）。S3：EV-SUP-005570（#139 八年与硕士）／005571（#495 未竟硕士与退学之惧）／"
    "005572（#139 第一年通勤与卧室）／005573（#139 兵役八个月或民役一年）；CL-RM-499598—499601，均 L4、supported。"
    "正文：4.1.1 1 215 CJK＋2 段；4.1.5 1 225 CJK＋2 段。"
    "分工处理：4.1.1 取“八年／论文／不愿退学”段，4.1.5 取“第一年生活／兵役选择”段，两节引文不重复；"
    "叙述明标“制度本体须以校方文件为准，归 4.1.6”，未越界作制度断言。"
    "S4：fill_link 4 行（SS-0003368／SS-0003372）；exceptions V17.4.1.1／4.1.5 open→supplemented；"
    "supplement 4 行（supp-V17-b013）。"
    "V17 第 4 章进度：已填 6 节（4.1.1／4.1.5／4.2.1／4.2.3／4.2.4／4.2.5），余 6 节（4.1.2／4.1.3／4.1.4／4.1.6／4.2.2／4.2.6）。"
    "门禁：--vol V17 卷内 0 FAIL；landing 19/19；锚序 0；重复锚 0；设计 3/3；第三十九件 47 项 0 FAIL；加粗 0；"
    "baseline 零漂移；sidecar／rule-dup／spec-pairing／gate-registry 全 PASS。"
    "非本批红：第二十四件 2 处在 V45 第11章呈审件（他线在途）。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute("insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
            [new_id, today, order, summary, content, created])
print(con.execute("select id,date,entry_order from entries where id=?", [new_id]).fetchall())
con.close()