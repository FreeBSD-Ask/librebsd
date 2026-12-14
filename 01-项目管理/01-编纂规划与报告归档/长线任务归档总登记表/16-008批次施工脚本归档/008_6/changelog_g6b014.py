# -*- coding: utf-8 -*-
"""008-6 g6-b014 收口：changelog。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
today = "2026-12-09"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = "008-6 g6-b014：V36 开批——10.1.1／10.1.3 T318 填充（4 claim，FreeBSD 10.0 官方发行注记）"

content = (
    "V36 首章试点：第 10 章 27 节全 skeleton，P1 证据盘点发现 10.0-RELEASE 官方发行注记已在库"
    "（ref 4091／3910 单块 20 718 字符，source_type=academic_work、layer 2），可整段逐字引。"
    "S3：EV-SUP-005574（clang 默认平台不再构建 GCC）／005575（pc98 等仍构建，r255321）／"
    "005576（GNU patch／sort 由 BSD 版替代，r255191／r241511）／005577（ar／ranlib／bc／dc 的 BSD 版）；"
    "CL-RM-499602—499605，均 L3、supported。"
    "正文：10.1.1 1 228 CJK＋2 段；10.1.3 1 215 CJK＋2 段。"
    "S4：fill_link 4 行（SS-0006568／SS-0006570）；exceptions V36.10.1.1／10.1.3 open→supplemented"
    "（doc_mine／ref:4091）；supplement 4 行（supp-V36-b014）。"
    "P1 盘点（第 10 章后续可用源）：10.3.x（pkg，注记内 pkg 段）／10.4.x（bhyve 段）／10.5.1（BIND 移除、unbound 导入段）"
    "均可按同法自 ref 4091 切段；10.1.2 需 clang 3.3 版本更新句与公告（ref 2140 仅 97 字符）另行配对。"
    "门禁：V36 卷内本批 0 FAIL（5 处 FAIL 属 2.9.1／6.10.1／6.10.3 存量）；其余门禁见批记。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute("insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
            [new_id, today, order, summary, content, created])
print(con.execute("select id,date,entry_order from entries where id=?", [new_id]).fetchall())
con.close()