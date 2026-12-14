# -*- coding: utf-8 -*-
"""008-6 g6-b088 收口：changelog 写入（V36 第 9 章三节填充＋新登记 9.x 发行注记四份）。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
assert con.execute("select count(*) from entries where id=?", [new_id]).fetchone()[0] == 0
today = "2026-12-11"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = ("008-6 g6-b088：V36 第 9 章 9.4.2／9.6.3／9.8.1 三节 T318 填充；"
           "新登记 FreeBSD 9.0／9.1／9.2／9.3 发行注记四份（ref 11549—11552）")

content = (
    "承接 U-11 已裁路径（修 ingest 后逐章抓取注记登记再填）。抓取 https://www.freebsd.org/releases/"
    "{9.0R,9.1R,9.2R,9.3R}/relnotes/ 与 9.0R/relnotes-detailed/ 四份 HTML，落 "
    "03-文献下载/06-html-snapshots/（该目录 .gitignore，不入库）；ingest-all 登记为 ref 11549（9.0 注记，fulltext 10 507 字符）、"
    "11550（9.0 详细注记，52 768）、11551（9.1，12 563）、11552（9.2，2 680），并补登记 raw_source 三行（SRC-ref:11543／11550／11552）。"
    "同次 ingest 一并登记其余 8 个未入库快照（ref 11540—11548），属“落盘文件应入库”通则，非本组计划内。"
    "S3：三节各两 claim、两 evidence，共 evidence 6（EV-SUP-005907—005912）、claim 6（CL-RM-499989—499994）、claim_evidence 6。"
    "9.4.2 用 9.2 注记（ZFS TRIM 默认启用＋四 tunable；lz4 压缩）；9.6.3 用 9.0 详细注记（Capsicum 能力模式；两内核选项入 GENERIC）；"
    "9.8.1 用 9.0 详细注记（bsdinstall 集成进 ISO）与 9.3 注记（release.sh 用 pkg(7) 填充 DVD）。"
    "正文三篇 1229／1215／1214 CJK（入纲块正文，不含题注与文献，FR-031 口径），各含两段长引文。"
    "辨析要点：恢复速度属机制推断而非文本直述；用户空间改造清单属推断；“承诺”为编纂判断。"
    "S4：fill_link 6 行、exceptions V36.9.4.2／9.6.3／9.8.1 open→supplemented、supplement 6 行（supp-V36-b088）。"
    "门禁：补证链 43 件本组三节 0 FAIL（全库 617 FAIL 属他线，无一条指向 ref 11543／11550／11552）；"
    "landing 19/19；subdesign 3/3；title 47 项 0 FAIL；glyphs 0；bold 0；sync-baseline 零漂移；"
    "evidence-labels 2 处 FAIL 在 V13.3.3／V48.4.12.5（他线件，只披露）；sidecar／rule-dup／spec-pairing／gate-registry 全 PASS。"
    "水位锁：acquire 499989—499994；写前 guard PASS、rotate pre；写后 release。"
    "遗留：V36 余 163 skeleton（第 3—9 章与第 16 章源仍缺，第 10／12—15 章受邻近证据耗尽与外部比较源阻断）；"
    "V17 六节待 U-03／U-09 裁定；V51／V53／V54／V74 待 U-06／U-12。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order,summary from entries where id=?", [new_id]).fetchall())
con.close()
