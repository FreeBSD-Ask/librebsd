# -*- coding: utf-8 -*-
"""008-6 g6-b011 收口：changelog。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
today = "2026-12-08"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = "008-6 g6-b011：V17 4.2.1／4.2.4 T318 填充（4 claim），OCR 本内切出无缺陷长跨度直引"

content = (
    "U-03 部分解锁：在 ref 822（Just for Fun OCR 本）内按 U+00AD 与 OCR 错字模式扫描，"
    "切出多段 200—1336 字符的连续无缺陷跨度，证明“可直引但须避开软连字符与断行错字”，"
    "据此填 4.2.1（早年、家世与求学起点）与 4.2.4（购机与工程起跑）两节。"
    "S3：EV-SUP-005562／005563／005564／005565；CL-RM-499590／499591（4.2.1A/B）、"
    "CL-RM-499592／499593（4.2.4A/B），均 L4、supported；quote 由库内 fulltext_blocks 按起止锚切段生成，"
    "断言 q in block_content 且不含 U+00AD，保留原文换行。"
    "正文：4.2.1 1 261 CJK＋2 段引文；4.2.4 1 205 CJK＋2 段引文（均 ≥1200、≥2 段，T318 达标）。"
    "S4：fill_link 4 行（SS-0003374 block1/2、SS-0003377 block1/2）；exceptions V17.4.2.1／4.2.4 open→supplemented"
    "（doc_mine／ref:822）；supplement 追加 4 行（supp-V17-b011）。"
    "门禁：audit-supplement-chain --vol V17 本卷 0 FAIL（全库 573 为他卷）；outline-landing 19/19；锚序 0；"
    "重复锚 A/B 0；小节设计 3/3；第三十九件 47 项 0 FAIL；加粗 0；sync-baseline 零漂移；"
    "sidecar 0；rule-dup 4/4；spec-pairing PASS；gate-registry 8/8。"
    "两处非本批红：第二十四件 2 处直角引号在 V45 第11章呈审件（他线在途）；第六件 4 处占位 claim 为 tests 夹具。"
    "其余 7 节（4.1.1—4.1.6、4.2.3、4.2.5、4.2.6、4.2.2）仍待 U-03 裁定与 U-09 改题。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order from entries where id=?", [new_id]).fetchall())
con.close()