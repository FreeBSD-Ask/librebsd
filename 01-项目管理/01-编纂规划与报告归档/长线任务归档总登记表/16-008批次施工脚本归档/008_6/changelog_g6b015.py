# -*- coding: utf-8 -*-
"""008-6 g6-b015 收口：changelog。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
today = "2026-12-09"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = "008-6 g6-b015：V36 10.3.1／10.4.1／10.5.1 T318 填充（6 claim，10.0-RELEASE 注记）"

content = (
    "同法自 ref 4091（10.0-RELEASE 发行注记）切段。"
    "S3：EV-SUP-005578（pkg 六工具移除、pkg(7) 入口）／005579（pkg2ng 转换，r257444）／"
    "005580（bhyve 准入线 VT-x／EPT，r245652）／005581（virtio 净室实现，r227652）／"
    "005582（BIND 移出、unbound 导入）／005583（nslookup／dig 连带移出，r255949）；CL-RM-499606—499611，均 L3、supported。"
    "正文：10.3.1 1 215 CJK、10.4.1 1 225 CJK、10.5.1 1 215 CJK，各 2 段引文。"
    "S4：fill_link 6 行（SS-0006574／SS-0006577／SS-0006580）；exceptions 三行 open→supplemented；"
    "supplement 6 行（supp-V36-b015）。"
    "第 10 章进度：已填 5 节（10.1.1／10.1.3／10.3.1／10.4.1／10.5.1），余 22 节。"
    "门禁：V36 卷内第 10 章 0 FAIL（卷内 5 处存量属 2.9.1／6.10.1／6.10.3）；其余门禁见批记。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute("insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
            [new_id, today, order, summary, content, created])
print(con.execute("select id,date,entry_order from entries where id=?", [new_id]).fetchall())
con.close()