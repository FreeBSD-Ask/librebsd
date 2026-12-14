# -*- coding: utf-8 -*-
"""008-6 g6-b094 收口：changelog（U-12 起：V51 回映条目 T318 填充）。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
assert con.execute("select count(*) from entries where id=?", [new_id]).fetchone()[0] == 0
today = "2026-12-12"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = ("008-6 g6-b094：U-12 起 V51 回映条目 T318 填充——2.2.2／2.4.4／2.4.5／3.1.1 四节 filled，"
           "6 个 ROW_MINE 块（L4）")

content = (
    "**依据**：U-12 试点（b091／b092）60 条样本回映 15 条（25.0%），ykla 2026-12-12 选“试点回映＋退池”。"
    "**填充**：4 节 skeleton→filled，6 个 ROW_MINE 块（L4，块体与 V51 既有 2026-09-14 战役同形）——"
    "2.2.2 用 1999 年 freebsd-hackers BUF_LOCK 非阻塞锁建议（CL-RM-489613，前 DragonFly 期锁策略表述）；"
    "2.4.4 用 2004 年 CAPS 就绪邮件（CL-RM-014690，整体替换 getpwnam 家族）；"
    "2.4.5 用吉祥物 ASCII 与 logo 三邮件（CL-RM-014664／014677／014678）；"
    "3.1.1 用 2009 年 mount_hammer 补丁新人自陈（CL-RM-014654）。"
    "**台账**：fill_link 6（SS-0011310／0011324／0011325×3／0011344）；例外台账 4 行 open→supplemented"
    "（resolution_kind=row_mine，ref 记 `ROW_MINE:<db>.messages.<id>`，与 V07／V10 row_mine 行同形）；"
    "ROW_MINE 块不走补证台账（U-13 口径）。**未填**：2.7.6（SS-0011343，CL-RM-498095）源为 ref11157"
    "（Slashdot IRC 访谈），该 ref 在 references_fulltext 无 fulltext_blocks，DOC_MINE 块锚无法成立，留待 b095 先登记块；"
    "2.6.1／2.7.1 已 filled（0 块旧战役 prose 体），回映条目 014685／494862 为重复候选不入。"
    "**回映余量**：V51 卷级候选 1 427 条，两轮抽样回映率≈25%（约 350 可回映，散落 188 skeleton）；"
    "已回映 15 条中 6 条入本批、8 条落在已 filled 节、1 条待块登记；余 1 397 条仍须逐条判读（不可按 match_score 分档）。"
    "**V51 现状**：87 filled／184 skeleton。**门禁**：supplement-chain V51 零失败（全库余 FAIL 均他线）；"
    "outline-landing 19/19；subdesign 3/3；md-quote-glyphs／md-bold-spacing V51 零失败；evidence-labels 仍仅他线 4.12.5 错标；"
    "sync-baseline 零漂移；longline 21 线一致；sidecar 零残留；rule-dup 4/4；gate-registry 8/8。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order from entries where id=?", [new_id]).fetchall())
con.close()