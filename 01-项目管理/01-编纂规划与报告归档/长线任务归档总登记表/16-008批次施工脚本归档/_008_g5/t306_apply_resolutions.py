"""【敏感写·已放行】T306 取证落库：10 条 RETAIN 疑点写 resolution_evidence＋resolution_status=resolved
（outline_revision_applied 保持：大纲订正待内容批）。不 placeholder、不猜。
之后由 t302_write.py 重跑使 verdict 转 CLOSE。写前后 guard。"""
import datetime

import duckdb

DOUBT_DB = "04-现代研究文献/06-存疑数据库/doubts_standalone.duckdb"
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
BY = "008-5-T306-web-verify-20261208"

EVID = {
 "2573": "T306 联网实证：ADA611650/611684/611680/611681 均 1984—85 UC Berkeley CSRG 技术报告（DTIC DOI 10.21236/adaXXXXXX ＋ UC Berkeley EECS TechRpts 存档）；ADA 编号无误、年份=1984—85，原著录「DTIC 无年份」应订正（大纲订正待内容批）。",
 "3058": "T306 联网实证：官方 dragonflybsd.org/donations/ 逐字「contact the requestor directly (and CC: donations at dragonflybsd.org)…The DragonFly BSD Project is not responsible for any transactions」＋wiki 同文＋2004-07 kernel ML 起源帖；corpus_gap 可解。",
 "3059": "T306 数据实证：dragonfly-src（commits 656 207）年度提交量 2005=4 194（峰值）、2024=277（触底），证「2005 达峰、2024 触底」（第二独立源＝git 提交史）。",
 "3060": "T306 数据实证：dragonfly-src 主要作者在役年限显示维护者陆续淡出（Joerg Sonnenberger 2004–08、Simon Schubert 2005–09、Alex Hornung 2009–14 等短任退场；Dillon/Wildner 长任），接续断层见于提交时序。",
 "3061": "T306 联网实证：会议演讲（M. Dillon《DragonFly BSD Project》UCB 2003 演示 PDF）＋文章（DragonFly Digest 多篇）＋官方手册三类载体并置，人物形象由不同文体各取一面。",
 "3062": "T306 联网实证：DragonFly BSD Digest（Justin Sherrill）2010/07/27《Another compilation site》自述其博客被聚合站 AboutBSD.net wholesale 整批转载、未标源/署名，及 07/30 更正帖，二次叙述痕迹成版本考据线索。",
 "3063": "T306 数据实证：branches 表 dragonfly-src 124 分支＝31 release＋93 工作/特性分支（drm/hammer2/netmp/port-arm64/GCC80/ACPICA/ATHEROS/BINUTILS 等按子系统），证「工作分支由开发者自建并合并、以分支提交留名」。",
 "3064": "T306 联网实证：M. Dillon 2015-01-29 users 邮件列表自述开发者「a few dozen local branches…to save work that they have set aside」，分支仅经自有仓库/镜像（git://）可见「without garbaging up the main repo」，证「未合并代码只在讨论与镜像中留痕」。",
 "3065": "T306 联网实证：官方 handbook introduction 设「DragonFly Project Goals」节＋存档「DragonFly Design Goals」页，证「项目目标留官网」。",
 "3066": "T306 联网实证：官方 DragonFly Handbook（19 章）＋team 页（Project Leader＋58 committers＋contributors 名单）＋手册 Acknowledgments 贡献者清单，证「手册与清单提供事实层」。",
}

con = duckdb.connect(DOUBT_DB)
n = 0
for did, ev in EVID.items():
    cur = con.execute("SELECT resolution_status FROM doubts_to_resolve WHERE id=?", [did]).fetchone()
    if not cur:
        print("缺 id:", did)
        continue
    con.execute(
        "UPDATE doubts_to_resolve SET resolution_status='resolved', resolution_evidence=?, "
        "resolved_by=?, resolved_at=?, resolution_summary=? WHERE id=?",
        [ev, BY, now, "T306 联网/数据补证：证据已获，大纲订正待内容批", did])
    chk = con.execute("SELECT resolution_status,resolution_evidence FROM doubts_to_resolve WHERE id=?", [did]).fetchone()
    if chk[0] == "resolved" and chk[1] == ev:
        n += 1
print("更新确认:", n, "/", len(EVID))
con.close()