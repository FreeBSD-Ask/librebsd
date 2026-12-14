# -*- coding: utf-8 -*-
"""008-6 g6-b006 收口：changelog 写入（当日 entry_order=max+1）。"""
import duckdb
from datetime import datetime

DB = "01-项目管理/00-变更记录/changelog.duckdb"
con = duckdb.connect(DB)
max_id = con.execute("SELECT max(id) FROM entries").fetchone()[0]
today = "2026-12-08"
order = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
summary = "008-6 g6-b006：V12 4.6.2 骨架填充（3 条 TUHS 源码 claim）；并纠正 S3 两段引文非逐字拼接"
content = (
    "S0 前置：title.ok／land.ok 齐备；S1 先库后网，复用 ref11236（TUHS 3BSD，web_archive，layer 3）。"
    "S3 新增 EV-SUP-005559／005560＋CL-RM-499587／499588（TUHS 3BSD dh.c 头注、conf.c bdevsw 块）。"
    "2026-12-08 重取原件复核发现两段 quote 非逐字：dh.c 头注被截断并人为补“*/”；conf.c 跨“{”与“#ifdef ERNIE”把 bdevsw／cdevsw 两块拼接。"
    "按红线“引用逐字保真”纠正为三个连续块（dh.c 全头注、bdevsw 全块、cdevsw 全块），新增 EV-SUP-005561＋CL-RM-499589，"
    "三条 claim 文本按 ERNIE 条件与 conf.c 版本 2.1（1/5/80）校正。"
    "S4 回填：fill_link 三行（CL-RM-499587／499588／499589→SS-0002343，block 1—3）；"
    "exceptions/V12.tsv V12.4.6.2 open→supplemented（doc_mine／ref:11236／CL-RM-499587）；supplement/V12.tsv 追加 3 行（supp-V12-b080）。"
    "正文 1 564 CJK＋3 段逐字引文（≥2 段、≥1200 字，T318／FR-031 达标），补入“存档残缺”限度与 ERNIE 条件两处史实要点。"
    "门禁：补证链本批 0 FAIL（V12 存量 751 FAIL＝D2 679／D4 38／D3 34，其中块形 516 处，成因是抬头批次串嵌全角括号致正则 [^）]+ 截断，非本批）；"
    "outline-landing 19/19 PASS；题名 47 项 0 FAIL；小节设计 3/3 PASS；锚序 0；重复锚 A/B 0；直角引号 0；加粗空格 0；"
    "sync-baseline 零漂移；长线 21 条一致（3 条过期告警）；gate-registry 8/8；sidecar 0；rule-dup 4/4；spec-pairing PASS；"
    "evidence-labels 4 处错标在 3-10-3.md／3-11-1.md（非本批）。"
)
created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
new_id = max_id + 1
con.execute("INSERT INTO entries (id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
            [new_id, today, order, summary, content, created])
print(con.execute("SELECT id,date,entry_order,summary FROM entries WHERE id=?", [new_id]).fetchall())
con.close()