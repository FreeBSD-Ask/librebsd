# -*- coding: utf-8 -*-
"""008-6 g6-b007 前置核查收口：changelog 写入。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
today = "2026-12-08"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = "008-6 g6-b007 前置：V17 第 4 章 12 节补证核查（9 节有料无善本／2 缺料／1 题名相悖），全维持 skeleton"

content = (
    "U-03 由“待裁”转“有据可判”。S1 库内先行：Just for Fun 三条目 ref 822（OCR 全本 896 块／484 222 字符）、"
    "ref 823（269 块／26 004 字符）、ref 1577（16 块／44 719 字符）；芬兰国家传记 ref 3757 仅 320 字符书目卡；"
    "ref 10682／10683／11444／11445／11354／11369／10880 均无 fulltext。"
    "善本判定：823／1577 正文含 “Scan to Download” 广告行、概括体，判第三方摘要，非原著不可作 L4；"
    "822 为 OCR 本，同句实测 eatn／1ought／1ope／.niversity／eaching／199 1 等错误（1 500 字符约 2—5 处），长引文必带噪声。"
    "逐节判定：有料无善本 9 节（4.1.1／4.1.2／4.1.3／4.1.4／4.1.5／4.2.1／4.2.3／4.2.4／4.2.5）；"
    "连料不足 2 节（4.1.6 需 HY 学位结构官方件、4.2.6 需独立访谈/传记正文）；"
    "题名与史料相悖 1 节（4.2.2「从医学到计算机」，822#136 明言专业未定→计算机主修、物理数学辅修，全库无医学就读记录）。"
    "结论：12 节均不可按 T318 填，维持 skeleton，零块写入、零库写。"
    "新增 U-09（4.2.2 题名缺陷，系 g6-b001 T317 所拟，建议改为「专业未定与转向计算机」）。"
    "待裁三选项：A（推荐）T306 联网补证取 JFF 正规文本按页码定位＋HY/TKK 学位与课程官方文档＋1992 访谈；"
    "B 降格“纸页＋短引文”须走 ADR；C 4.1.6／4.2.6 判 closed/unresolvable、余 9 节待 A。"
    "记录：03-原始史料库/06-考据记录/20261208_008-6-g6b007-V17第4章补证前置核查.md。"
    "门禁：md-quote-glyphs 0；第四十四件 0；第四十九件 PASS。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order,summary from entries where id=?", [new_id]).fetchall())
con.close()