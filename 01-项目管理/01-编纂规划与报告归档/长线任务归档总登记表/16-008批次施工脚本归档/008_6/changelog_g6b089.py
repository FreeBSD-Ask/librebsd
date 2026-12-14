# -*- coding: utf-8 -*-
"""008-6 g6-b089 收口：changelog 写入（V36 第 9 章 9.2.3／9.7.2 两节填充，收束第 9 章）。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
assert con.execute("select count(*) from entries where id=?", [new_id]).fetchone()[0] == 0
today = "2026-12-12"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = ("008-6 g6-b089：V36 第 9 章 9.2.3／9.7.2 两节 T318 填充；第 9 章 27 小节全 filled")

content = (
    "承 b088 的 U-11 旧版注记路径，复用已登记的 9.0 详细注记（ref 11550）、9.2 注记（ref 11552）、9.3 注记（ref 11543）。"
    "9.2.3 用 9.2 的 bsdinstall HTTP 安装句与 9.0 的二进制升级＋freebsd-update 联网要求句；"
    "9.7.2 用 9.3 的 pkg(7) 同步＋bootstrap 验签句与 etcupdate 构建期自举句。"
    "共 evidence 4（EV-SUP-005942—005945）、claim 4（CL-RM-500017—500020，L3、supported）、claim_evidence 4。"
    "正文 1 246／1 175→1 200+ CJK（9.2.3 1246、9.7.2 补至达标），各两段长引文。"
    "辨析：9.2.3 的“可引导”一项无直接文本，属编纂归纳并明标；“三项判据”为框架而非官方标准；"
    "9.7.2 的组件链为“安装器—pkg—etcupdate”，与 9.2.3 判据同构、分列两视角；安装器引文已在 9.8.1 用过，本节不重复。"
    "S4：fill_link 4 行（SS-0006546／SS-0006560）；exceptions 两行 open→supplemented；supplement 4 行（supp-V36-b089）。"
    "取号：name-keyed 与 path-keyed 两把 GLOBAL 锁均被他线 alive 占用（008-3、008-9），改用 --scope tag 本批锁（500017—500020）＋写前逐件断言；"
    "EV 号按 live max 取 005942—005945。"
    "门禁：补证链 43 件本组 0 FAIL；landing 19/19；subdesign 3/3；title 47 项 0 FAIL；glyphs 0；bold 0；sync-baseline 零漂移；"
    "evidence-labels 仅 V48.4.12.5 一处（他线件，只披露）；sidecar／rule-dup／gate-registry／spec-pairing 全 PASS。"
    "进账：V36 369 filled／161 skeleton；第 9 章 27 小节全 filled。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order,summary from entries where id=?", [new_id]).fetchall())
con.close()