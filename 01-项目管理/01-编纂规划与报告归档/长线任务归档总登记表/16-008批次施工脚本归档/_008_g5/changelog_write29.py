"""写 changelog：008-5 T318 填充 b024 V68 11.5.4（退出后组织页的取回）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b024：V68 11.5.4 skeleton→filled（退出后组织页的取回，三处入口实测，复用 claim 避锁）"
CONTENT = (
    "008-5 第二十三例 T318。11.5.4「退出后组织页的取回」：**复用既有 claim 不写库**（避 008-9 长锁）。"
    "三处入口实测：① google-melange 2015 组织页原链已重定向到 GSoC 2026 首页（失效、取回为空）；"
    "② summerofcode.withgoogle.com 新站 Past Programs 归档按年只列 2016—2025 各届（起点 2016，2015 不在其中，前端渲染无结果）；"
    "③ 唯 Wayback 快照 ref 10125（2015-05 捕获）正文可读。DOC_MINE 块 ref10191#0 复用 claim CL-RM-499186（L3）+EV-SUP-005155"
    "（quote=「2025 Program 1261 projects...」逐字；抬头官方文档 L3），证归档只列近年完成项目、不覆盖 2015。"
    "论「归档仍留组织页」实为「仅 Wayback 存档保留，非官方现站保留」；三种失效机理（站点迁移／归档取舍／第三方存档固定）；归档学提醒记 URL 同时记快照时刻。"
    "**坑**：本次全程不 acquire 锁（复用现成 claim/evidence），绕开 008-9-V40 长锁（acquired 18:17，反复 acquire 撞 20+ 次），是争锁僵局下的正解——"
    "文档块只校验 claim 存在+status=supported，不要求 claim_evidence 行。**门禁**：V68.11.5.4 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 373→372。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-09"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already"); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("retry", repr(e)[:80]); time.sleep(2)