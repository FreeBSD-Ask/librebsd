# -*- coding: utf-8 -*-
"""008-6 · g6-b005 changelog 写入（id=3851）。"""
import duckdb

C = "01-项目管理/00-变更记录/changelog.duckdb"
con = duckdb.connect(C)
nid = con.execute("select coalesce(max(id),0)+1 from entries").fetchone()[0]
summary = ("008-6 g6-b005 试点复核＋judge 路由缺陷修复：V12 的 VOL_KW 裸词 joy（LIKE '%joy%'）"
           "把 Joyner/Joyce/enjoy/joystick/Joyent 误吸入 V12（V-012 候选 177 条中 159 条不含 bill joy），"
           "删除该词条后重判 group 6（45 998 行，V12 177→24）；V02 38＋V12 4 条 reviewer_a 复核落 _g6.review_b005"
           "（机判-复核一致 7/42，V02 加密史料 11 条 QUALIFIED、可疑标记多为误报）；52 条误路由归档 missroute_b005；"
           "reviewer_b 缺失（子代理通道整会话挂，三次 15min 零进展），本批为单评预核")
content = (
    "## 008-6 g6-b005 试点复核与路由缺陷修复（2026-12-07）\n\n"
    "### 一、路由缺陷（核心发现）\n\n"
    "- 现象：g6-b004 b002 批（V12 56 条）通读发现大量与 V12（BSD 伊始 1973—1981）无关的 claim——Intel 工程师 Eric Joyner 的网卡补丁、joystick 驱动、Joyent pkgsrc、enjoy 落款等。\n"
    "- 根因：`judge.rs` VOL_KW 含 `(12,\"joy\",0.65)`，路由 SQL 用 `LIKE '%joy%'` 子串匹配，命中 Joyner／Joyce／enjoy／joystick／Joybook／Joyent／DonJoy。\n"
    "- 量化：V-012 候选 177 条中 159 条不含 `bill joy`（90% 误路由）；v0 全部为 UNDECIDED（非已归卷）。\n"
    "- 修复：删除 `(12,\"joy\",0.65)`，保留 `(12,\"bill joy\",0.85)` 与 1bsd／2bsd／3bsd；重编译 claimaudit，第五十件 PASS。\n"
    "- 重判：`claimaudit judge --group 6 --batch 008-6-b005 --limit 50000 --apply` → 45 998 行；V12 177→24 条（保留真 Bill Joy 相关）。\n"
    "- 审计留痕：旧 177 条入 `_g6.slot_superseded_b005`、其余 46 018 条入 `slot_superseded_b005_rest`；52 条误路由入 `_g6.missroute_b005`。\n\n"
    "### 二、试点复核（reviewer_a 单评）\n\n"
    "- 范围：修复后 V02 38 条（b001）＋V12 4 条（b002，真 Bill Joy 相关）。\n"
    "- reviewer_a＝主会话独立判读（六维＋守序链复算）；**reviewer_b 缺失**——三次子代理派单均 15 分钟零 tool call（通道整会话性挂），已止损，未能双人盲评。\n"
    "- 结果：机判-复核五态一致仅 **7/42＝16.7%**；复核 QUALIFIED 12／NEEDS_EVIDENCE 20／NEEDS_COMPLETION 8／UNDECIDED 1／REJECTED 1。\n"
    "- 关键发现：V02 批 38 条是加密出口管制一手邮件（;login: 文章、邮件列表），quote 多数精确支撑 claim，**11 条可达 QUALIFIED**；g6-b003 可疑启发式在这批多为误报（实体少的长 claim 被误标）。反之 V12 批 52 条是纯误路由（应 REJECTED/T=1），说明可疑清单混合了「证据失配」与「路由错误」两类问题。\n"
    "- 落库：`_g6.review_b005`（42 行）、`_g6.missroute_b005`（52 行）；reviewer_b 字段如实标 `channel-unavailable-20261207`。\n\n"
    "### 三、门禁\n\n"
    "- guard-path PASS（11 表 184 671 行）；第五十件 PASS（95 .rs unsafe 0）；第三十九件 47 项 FAIL 0；sync-baseline 零漂移；常备四件 PASS。\n\n"
    "### 四、边界与待办\n\n"
    "- 本批为**单评预核**，不构成 FR-017/NFR-011 双人签署；QUALIFIED 12 条待 reviewer_b 恢复后盲评确认。\n"
    "- 可疑启发式（T301c）对短实体长 claim 误报率高，且不区分路由错误；后续应把「路由错误」与「证据失配」分列。\n"
    "- U-07 追加：judge 除 E 维不核 claim↔quote 外，路由层亦需审查全部单词条（joy 之外还有无同形风险，如 hz／holt 等短词待查）。\n"
)
con.execute("INSERT INTO entries (id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
            [nid, "2026-12-07", 1, summary, content, "2026-12-07 11:25:00"])
print("written id", nid)
