# -*- coding: utf-8 -*-
"""008-5 T318 整改 b118 落账：V68 7.4 章五节 FR-031 整改收口（补长引文/≥1200 CJK/GB/T 7714），
并补登 D24832（cap_netdb）为 ref11620＋CL-RM-500418，回写 V68.9.1 台账（open→supplemented）。"""
import datetime
import duckdb

C = "01-项目管理/00-变更记录/changelog.duckdb"
NOW = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
DATE = "2026-12-13"

SUMMARY = ("008-5 T318 整改 b118：V68 7.4.1-7.4.5 FR-031 整改收口——补足 2 段长引文/节、CJK≥1200、"
           "GB/T 7714；新登 D24832（cap_netdb，ref11620/CL-RM-500418）；V68.9.1 台账 open→supplemented")

CONTENT = (
    "7.4 章五节按 FR-031 标准整改（b114 原填仅骨架量偏薄、英文长引文不抵 CJK）："
    "7.4.1 CJK 1223／7.4.2 1244／7.4.3 1278／7.4.4 1251／7.4.5 1243（均≥1200），各 2 段 blockquote（bq=2），直角引号 0，"
    "均含 ## 文献 GB/T 7714 著录。引文全部锚已登记 claim（ref11582/CL-RM-500098、ref11619/CL-RM-500387）。"
    "7.4.3 原据未入库的 soc-status 周报题材行，整改为以 ref11619 详情页逐工具开发日志＋Approach 四阶段为可核主体，周报行明确标为设计阶段目验、未核（不作定论）。"
    "7.4.4 以详情页 Differential 表逐条评审状态为硬证据（D25604 traceroute6 Accepted；D25905/fsck_msdosfs、D21276/fsdb、D21305/fsck_ffs、D26236/file 均 Under Review），区分“目标清单”与“评审状态”两层。"
    "7.4.5 新登 reviews.freebsd.org D24832 为 ref11620（title“libcasper: Create a minimal cap_netdb service”，作者 Ryan Moeller，2020-05-13 提交），"
    "清洗全文入库 fulltext 6867 字；claim CL-RM-500418（L3），evidence EV-SUP-099230（quote“Create a casper service for netdb functions… I'm working on capsicumizing sockstat and needed this one.”）＋claim_evidence 链接。"
    "D24832 summary 自述“为 sockstat 的 capsicum 化而建”，坐实 cap_netdb 属社区工作线、非 2020 GSoC（与 Shubh Gupta 的工具改造线分属两线）。"
    "同时补齐 CL-RM-500387（ref11619）此前缺失的 claim_evidence 链接并追加 casper 服务引文 evidence EV-SUP-099233（quote“The application might need a service such as a DNS lookup…”），500387 现 5 evidence 全链。"
    "台账回写：exceptions/V68.tsv V68.9.1.1—9.1.5 status open→supplemented、resolution_kind none→doc_mine（5 行，逐字节其余不动）；"
    "supplement/V68.tsv 追加 7 行（D1 补证记录：11598/CL-RM-500176、11599/CL-RM-500177，按 9.1 各节实际 DOC_MINE 块映射）。"
    "范围内附修：6.2.3 一处加粗空格（`是**学生自述**`→`是 **学生自述**`，第二十八件）。"
    "门禁（只报我范围）：43 supplement-chain V68 段 0 FAIL（V57/他卷 762 为别线漂移不代改）；37 outline-landing PASS 19/19；24 md-quote-glyphs T1 0 处；"
    "28 md-bold-spacing 我 43 节 0 FAIL（余 5.7/5.8/6.1 他批漂移）；39 title-consistency B3/B6/C8b/J1 FAIL 全为他卷（V73/V06/V42/V13 等），本批节题不在其中。"
    "登记脚本（script/_008_g5/register_2020_detail.py、register_netdb_d24832.py、fix_500387_links.py、fix_v68_91_ledger.py、fix_v68_supplement_91.py）不入库。"
)

con = duckdb.connect(C)
con.execute("BEGIN TRANSACTION")
mx = con.execute("SELECT max(id) FROM entries").fetchone()[0]
nid = int(mx) + 1
eo = con.execute("SELECT coalesce(max(entry_order),0) FROM entries WHERE date=?", [DATE]).fetchone()[0]
neo = int(eo) + 1
con.execute(
    "INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
    [nid, DATE, neo, SUMMARY, CONTENT, NOW])
con.execute("COMMIT")
row = con.execute("SELECT id,date,entry_order,substr(summary,1,50) FROM entries WHERE id=?", [nid]).fetchone()
print("INSERTED:", row)
n = con.execute("SELECT count(*) FROM entries WHERE id=?", [nid]).fetchone()[0]
assert n == 1
con.close()