# -*- coding: utf-8 -*-
"""008-6 g6-b012 收口：changelog。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
today = "2026-12-08"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = "008-6 g6-b012：V17 4.2.3／4.2.5 T318 填充（4 claim），课程与家庭/母语两节转 filled"

content = (
    "承 g6-b011 同法：在 ref 822 内切无 U+00AD、无 OCR 错字的连续跨度。"
    "S3：EV-SUP-005566（#215 VMS→Ultrix）／005567（#218 十六用户许可与三十二人课）／"
    "005568（#108 轮流居住与经济拮据）／005569（#130 芬兰中学特色科目与拉丁语）；"
    "CL-RM-499594—499597，均 L4、supported。"
    "正文：4.2.3 1 237 CJK＋2 段引文；4.2.5 1 223 CJK＋2 段引文。"
    "S4：fill_link 4 行（SS-0003376／SS-0003378）；exceptions V17.4.2.3／4.2.5 open→supplemented（doc_mine／ref:822）；"
    "supplement 追加 4 行（supp-V17-b012）。"
    "V17 已填 4 节（4.2.1／4.2.3／4.2.4／4.2.5），余 8 节（4.1.1—4.1.6、4.2.2、4.2.6）。"
    "门禁：--vol V17 卷内 0 FAIL；landing 19/19；锚序 0；重复锚 0；设计 3/3；第三十九件 0；加粗 0；"
    "baseline 零漂移；sidecar／rule-dup／spec-pairing／gate-registry 全 PASS。"
    "非本批红：第二十四件 2 处在 V45 呈审件（他线在途）。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute("insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
            [new_id, today, order, summary, content, created])
print(con.execute("select id,date,entry_order from entries where id=?", [new_id]).fetchall())
con.close()