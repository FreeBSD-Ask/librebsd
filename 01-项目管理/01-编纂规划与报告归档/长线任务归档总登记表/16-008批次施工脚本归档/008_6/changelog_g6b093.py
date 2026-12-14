# -*- coding: utf-8 -*-
"""008-6 g6-b093 收口：changelog（U-03 裁 A：V17 第 4 章 4 节 T306 联网补证）。"""
import duckdb
from datetime import datetime

con = duckdb.connect("01-项目管理/00-变更记录/changelog.duckdb")
new_id = con.execute("select max(id) from entries").fetchone()[0] + 1
assert con.execute("select count(*) from entries where id=?", [new_id]).fetchone()[0] == 0
today = "2026-12-12"
order = con.execute("select coalesce(max(entry_order),0)+1 from entries where date=?", [today]).fetchone()[0]

summary = ("008-6 g6-b093：U-03 裁 A 落地——V17 第 4 章 4.1.2／4.1.3／4.1.4／4.1.6 以赫尔辛基大学"
           "计算机系官方件 4 份（ref 11570—11572／11577）T306 联网补证填充，8 claim／8 evidence")

content = (
    "**源（T306 联网补证）**：赫尔辛基大学计算机科学系官方站存档四件，exa 取正文后落 "
    "`04-现代研究文献/03-文献下载/06-html-snapshots/`（1994_UH_CS_overview／educational_program／"
    "course_descriptions、2010_UH_CS_department_history，均 .md 转写），`dbtool ingest-all` 入库为 "
    "ref 11570（课程目录）／11571（教育计划）／11572（系况介绍）／11577（系史页），并登记 "
    "`raw_source`（primary／web_fetch_official／content_hash＋text_hash 双哈希）。同批入库 5 件旧 FreeBSD 注记"
    "（3.5R／4.11R／6.4R／7.4R 与他件 1995 学习指南），属既有下载件补登记。"
    "**填充**：8 claim（CL-RM-500083—500090）／8 evidence（EV-SUP-006026—006033），四节各两条逐字引文——"
    "4.1.2 以 Programming in C（2 cu，ANSI-C 与 UNIX 系统接口）与 UNIX Networking（4 cu，UNIX 环境协议与分布式应用）"
    "证“课程条件”；4.1.3 以主机更替（IBM 1620／Elliott 803／Burroughs B6500 系→DEC VAX 8800、ABC／MikroMikko 自购微机、"
    "FUNET 接入 Internet）与 AT&T 3B2 受赠（Unix 与 C）证“新机引进”；4.1.4 以暑期进产业打工挣钱（系方建议、"
    "27／40 单位每年）与 1991-93 硕士毕业 35／27／37 人、学习五到八年证“资助—购机”关联（购机资金构成属推论，已披露）；"
    "4.1.6 以 1966-12-14 校务会议建系、Tienari 1969 年首任教授与研究生学位层级（M.Sc. 5 年→Ph.Lic. 3 年→Ph.D. 4 年、"
    "1991-93 年 5 博 8 副博）证“校方出处”。fill_link 8（SS-0003369／0003370／0003371／0003373），"
    "例外台账 V17 四处 open→supplemented，补证台账 +8 行。四节 CJK 1 205／1 224／1 285／1 210（FR-031）。"
    "**未填**：4.2.2 题名呈审待批（U-09）；4.2.6 需 Just for Fun 正规文本与独立访谈，archive.org 与 openlibrary 均不可达，"
    "维持 skeleton；V17 现 58 filled／2 skeleton。**门禁**：supplement-chain V17 零失败（全库余 FAIL 均他线：V74 D2 抬头、"
    "ref52 D4 等，只披露不代改）；outline-landing 19/19；subsection-design 3/3；title-consistency 47/47；"
    "md-quote-glyphs／md-bold-spacing V17 零失败；九判据（claimaudit verify 等价 SQL）9/9 PASS；sync-baseline 零漂移；"
    "longline-status 21 线一致（3 条他线 title-design 过期告警）；evidence-labels 唯一错标为他线 4.12.5（CL-RM-499720 L3→L4）；"
    "audit-sidecar-backup 零残留；audit-rule-dup 4/4；audit-spec-pairing PASS；audit-gate-registry 8/8。"
)

created = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S.%f+08")
con.execute(
    "insert into entries (id,date,entry_order,summary,content,created_at) values (?,?,?,?,?,?)",
    [new_id, today, order, summary, content, created],
)
print(con.execute("select id,date,entry_order,summary from entries where id=?", [new_id]).fetchall())
con.close()
