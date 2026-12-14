# -*- coding: utf-8 -*-
"""008-6 g6-b093 · V17 第 4 章 4.1.2／4.1.3／4.1.4／4.1.6 T306 联网补证填充。

源：赫尔辛基大学计算机科学系官方件四份（2026-12-12 exa 抓取入库）：
     ref 11570 1994 课程目录（C 与 UNIX 网络课程）、
     ref 11571 1994 教育计划（学分与暑期打工）、
     ref 11572 1994 系况介绍（主机与 SPARC 网络、毕业数）、
     ref 11577 系史页（建系、3B2 捐赠、学位层级）。
⚠ 若正文写后扩写（CJK 补至 1 200+），以工作树 .md 为准。
"""
import json
import os
import re
import subprocess

import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b093"
SESSION = "DESKTOP-M5P610N:main-b093"
BATCH = "supp-V17-b093-008-6"
now = "2026-12-12 13:10:00"
SRC70 = "UNIVERSITY OF HELSINKI, DEPARTMENT OF COMPUTER SCIENCE. 3.2. Course descriptions[EB/OL].[1994]."
SRC71 = "UNIVERSITY OF HELSINKI, DEPARTMENT OF COMPUTER SCIENCE. 3.1. Educational program[EB/OL].[1994]."
SRC72 = "UNIVERSITY OF HELSINKI, DEPARTMENT OF COMPUTER SCIENCE. 1. Overview[EB/OL].[1994]."
SRC77 = "UNIVERSITY OF HELSINKI, DEPARTMENT OF COMPUTER SCIENCE. The history of the Department[EB/OL].[2010]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--scope", "tag", "--tag", TAG, "--session", SESSION, "--count", "8"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 7, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 9)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(8):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)


def blk(bid):
    row = r.execute("select id, block_content from fulltext_blocks where id=?", [bid]).fetchone()
    assert row is not None, bid
    return row[0], row[1]


b6224, t6224 = blk("1686224")
b6226, t6226 = blk("1686226")
b6316, t6316 = blk("1686316")
b6317, t6317 = blk("1686317")
b6265, t6265 = blk("1686265")
b6292, t6292 = blk("1686292")
b6309, t6309 = blk("1686309")
b6293, t6293 = blk("1686293")


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q
    assert "&#" not in q and "&amp;" not in q
    return q


# 4.1.2 赫尔辛基大学的计算机教育
q1 = cut(t6224, "Programming in C (2 cu)", "Programming in the large.")
q2 = cut(t6226, "UNIX Networking (4 cu)", "implementing distributed applications using these protocols.")
# 4.1.3 从主机教学到新机引进
q3 = cut(t6316, "In the 1960s and 1970s, computers were still large and expensive,",
         "was connected to the Internet.")
q4 = cut(t6317, "Systems software and programming languages were determined by which mainframe",
         "has risen to world-wide fame and use.")
# 4.1.4 学生资助与购机可能
q5 = cut(t6265, "In order to obtain a B.Sc. degree a student must earn 120 units",
         "variation in study efficiency among students.")
q6 = cut(t6292, "The department annually admits 200 students to major in computer science.",
         "(35...60 credit units) was completed by 108 students.")
# 4.1.6 学制叙述的校方出处
q7 = cut(t6309, "The proposal to establish a professorship in computing",
         "was appointed the first professor in computer science in 1969.")
q8 = cut(t6293, "There are two graduate degrees in Finland:",
         "eight Ph.Lic. degrees in the three year period 1991-93.")

# ── raw_source 登记（四份 UH 计算机系官方件；幂等：已存在则跳过） ──
SRC_META = {
    "SRC-ref:11570": ("11570", "1994", "https://archive.cs.helsinki.fi/www.cs.helsinki.fi/TR/A-1994/3/html/3.2.courses.html",
                      "1994_UH_CS_course_descriptions.md"),
    "SRC-ref:11571": ("11571", "1994", "https://archive.cs.helsinki.fi/www.cs.helsinki.fi/TR/A-1994/3/html/3.1.program.html",
                      "1994_UH_CS_educational_program.md"),
    "SRC-ref:11572": ("11572", "1994", "https://archive.cs.helsinki.fi/www.cs.helsinki.fi/TR/A-1994/3/html/1.Overview.html",
                      "1994_UH_CS_overview.md"),
    "SRC-ref:11577": ("11577", "2010", "https://archive.cs.helsinki.fi/www.cs.helsinki.fi/en/administration/history-department.html",
                      "2010_UH_CS_department_history.md"),
}
import hashlib

if not SKIP_DB:
    for sid, (pk, yr, url, fn) in SRC_META.items():
        if c.execute("select count(*) from raw_source where source_id=?", [sid]).fetchone()[0]:
            print("raw_source 已存在", sid)
            continue
        fp = ROOT + r"\04-现代研究文献\03-文献下载\06-html-snapshots\\" + fn
        fh = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        ft_txt = r.execute("select content from fulltext where reference_id=?", [pk]).fetchone()[0]
        th = hashlib.sha256(ft_txt.encode()).hexdigest()
        title = r.execute("select title from reference where id=?", [pk]).fetchone()[0]
        c.execute("""insert into raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,
          title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,
          first_hand,contemporary,retrospective,provenance_url,acquired_at,acquisition_method,
          legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision,
          date_start,date_end,date_certainty,date_display)
          values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [sid, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                   "references", pk, fh, title, "academic_work", "book", 2,
                   "source_tier=primary;status=active", yr, "year",
                   "University of Helsinki, Department of Computer Science",
                   False, False, False, url, "2026-12-12", "web_fetch_official",
                   "active", now, now, "db_fulltext",
                   "04-现代研究文献/03-文献下载/06-html-snapshots/" + fn, "content", th, 1,
                   yr + "-01-01", yr + "-12-31", "unknown", yr])
        print("raw_source 写入", sid)

EVS = [
    (evs[0], b6224, "SRC-ref:11570", q1,
     "1994 课程目录记：Programming in C（2 cu）以 ANSI-C 与 UNIX 系统接口为纲，兼及编程工具、程序组维护与大型程序设计。", 0.9),
    (evs[1], b6226, "SRC-ref:11570", q2,
     "1994 课程目录记：UNIX Networking（4 cu）讲 UNIX 环境常用协议、网络服务与分布式应用的设计实现。", 0.9),
    (evs[2], b6316, "SRC-ref:11577", q3,
     "系史页记：主机时代机型更替（IBM 1620／Elliott 803／Burroughs B6500 系→DEC VAX 8800），1980 年代自购 ABC／MikroMikko 微机，FUNET 接入 Internet。", 0.9),
    (evs[3], b6317, "SRC-ref:11577", q4,
     "系史页记：教学语言随主机（FORTRAN／Algol／COBOL），1980 年代 AT&T 3B2 捐赠带来 Unix 与 C，Torvalds 的 Linux 为 Unix 方面最著名成果。", 0.9),
    (evs[4], b6265, "SRC-ref:11571", q5,
     "1994 教育计划记：M.Sc. 须 160 学分单位加论文，暑期打工挣钱为系方建议，正常学生每年 27 单位。", 0.9),
    (evs[5], b6292, "SRC-ref:11572", q6,
     "1994 系况介绍记：1991-93 年硕士学位完成数 35／27／37 人，学习时长五到八年，打工拖慢学业、转学赫尔辛基理工大学者众。", 0.9),
    (evs[6], b6309, "SRC-ref:11577", q7,
     "系史页记：校务会议于 1966 年 12 月 14 日决定设系，1967 年秋首开课程，Tienari 于 1969 年任第一任计算机科学教授。", 0.9),
    (evs[7], b6293, "SRC-ref:11572", q8,
     "1994 系况介绍记：芬兰两个研究生学位（Ph.Lic. 3 年、Ph.D. 4 年）均建立在 M.Sc.（5 年）之上；1991-93 年授予 5 个博士与 8 个副博士学位。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin,
     "1993-94 课程目录设“Programming in C（2 学分单位）”课，以 ANSI-C 与 UNIX 系统接口为纲，兼及编程工具、程序组维护与大型程序设计。", evs[0]),
    ("CL-RM-%d" % (cmin + 1),
     "同目录设“UNIX Networking（4 学分单位）”课，讲 UNIX 环境常用协议、网络服务与分布式应用的设计实现，学分权重为 C 课的两倍。", evs[1]),
    ("CL-RM-%d" % (cmin + 2),
     "系史页记 1960-70 年代计算机由中央集中采购，教学主机历 IBM 1620、Elliott 803、Burroughs B6500 系，1980 年代末由 DEC VAX 8800 接替；同期系里已有 ABC、MikroMikko 微机，FUNET 接入 Internet。", evs[2]),
    ("CL-RM-%d" % (cmin + 3),
     "系史页记教学语言随主机而定（FORTRAN、Algol、COBOL）；1980 年代获赠 AT&T 3B2 带来 Unix 与 C，该系在 Unix 方面最著名的成果是学生 Linus Torvalds 于 1990 年代初开发的 Linux。", evs[3]),
    ("CL-RM-%d" % (cmin + 4),
     "1994 教育计划记：M.Sc. 须 160 学分单位加论文，多数学生暑期进产业打工挣钱且系里如此建议，正常学生每年 27 单位、特别勤勉者 40 单位。", evs[4]),
    ("CL-RM-%d" % (cmin + 5),
     "1994 系况介绍记：1991-93 年硕士学位完成数 35／27／37 人，硕士学习时长五到八年；许多学生因打工拖慢或中断学业，另有相当多学生转学赫尔辛基理工大学。", evs[5]),
    ("CL-RM-%d" % (cmin + 6),
     "系史页记：校务会议于 1966 年 12 月 14 日决定设立计算机科学系，1967 年秋首开课程，Martti Tienari 于 1969 年被任命为第一任计算机科学教授。", evs[6]),
    ("CL-RM-%d" % (cmin + 7),
     "1994 系况介绍记芬兰两个研究生学位——Ph.Lic.（3 年）与 Ph.D.（4 年）均建立在 M.Sc.（5 年）之上；产业高薪阻碍博士教育，1991-93 年授予 5 个博士与 8 个副博士学位。", evs[7]),
]
dates = {"SRC-ref:11570": "1994-01-01", "SRC-ref:11571": "1994-01-01", "SRC-ref:11572": "1994-01-01", "SRC-ref:11577": "2010-01-01"}
if not SKIP_DB:
    for idx, (ev, bid, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
                   dates[src], "year", conf, now, now])
    for cid, txt, ev in CLS:
        c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
          status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
          values (?,?,?,?,?,?,?,?,?,?,?)""",
                  [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
                   "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
        nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
        c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
                  [nid, cid, ev, "primary", now])

P412 = [
    "4.1.2 问该校计算机教育的课程条件由什么构成。1994 年系况介绍所附课程目录给出 C 语言与 UNIX 网络两门课程，正可回答“教什么”。",
    "引文 A：Programming in C（2 学分单位）——ANSI-C 的定义、UNIX 系统接口、编程工具与库、程序组的维护、大型程序设计。",
    "A 段说明 C 不是作为纯语法课开设的，而是以 UNIX 系统接口为纲：课程描述里“UNIX 系统接口”居于核心位置，工具与库、程序组维护、大型程序设计依次展开，指向的是在 UNIX 上做工程的能力。",
    "引文 B：UNIX Networking（4 学分单位）——UNIX 环境常用的数据通信协议、向应用提供的网络服务、协议的设计与实现原理，重点在分布式应用的实践面。",
    "B 段比 A 段更进一步：不只讲系统调用，而是讲协议与分布式应用；4 个学分单位是 C 课的两倍，说明网络在课程体系中的权重高于单门语言课。",
    "两条合起来支持 thesis 的“课程条件”：1993-94 年该校的计算机教育已把 UNIX 作为教学平台，语言（C）与网络（协议、分布式应用）分别设课，各成体系。",
    "辨析之一：课程目录是“应然”而非“实然”。设课不等于开课，开课不等于选上；目录只能证课程供给，不能证修读人数。托瓦兹是否修读这两门课，目录不载，须另找成绩单或当事人回忆。",
    "辨析之二：课程名后的“2 cu”“4 cu”是学分单位（credit unit），不是课时；同页学制说明给出换算——一个单位约合一周（40 小时）的学习量。",
    "辨析之三：C 语言课以 ANSI-C 为定义，说明 1990 年代初该校已按标准化 C 教学；而 Minix 及早期 Linux 用的是 K&R 时代的 C，两者不完全等同，引用时须分清。",
    "与 4.1.1 的分工：4.1.1 记学制框架（学位、学分、学期），本节记课程内容；框架回答“读几年”，课程回答“学什么”。",
    "与第 1 章的呼应：Minix 作为教学操作系统的地位，须放在这样的课程条件里看——学生已有 C 与 UNIX 网络的基础，Minix 才可能被当作“可改造的教材”。",
    "限度：课程目录只列课程名与内容提要，不给教材、参考书与考核方式；两门课用何教材、由谁主讲，文本不载。",
    "另一条限度：目录是 1994 年系况介绍所附，反映 1993-94 学年；托瓦兹入学在 1988 年，两个时点相距五年，课程条件可能有变，不能直接回推。",
    "小结：1993-94 年该校计算机教育的课程条件，文本层面可证 C 语言与 UNIX 网络两门课程的存在与内容；修读情况与 1988 年的课程面貌须另证。",
    "从史学看，课程目录是制度史的好材料：它不写个人，却规定了个人可能的学习路径；托瓦兹的“偶然”选择，正是在这样的课程供给里发生的。",
    "把课程条件写清楚，也是拒绝英雄叙事的一种方式：不是天才凭空造出内核，而是课程、机器与训练先铺好了路，个人选择才有落点。",
    "本节至此为止。",
]

P413 = [
    "4.1.3 问教学用机如何从主机转向新平台，引进的时点与课程如何对应。系史页给出主机更替与自购微机两条线。",
    "引文 A：1960-70 年代计算机昂贵，由财政部与政府计算中心集中采购；系里起初没有自己的机器，用的是大学计算中心的 IBM 1620、Elliott 803 与 Burroughs B6500/B6700/B7800；1980 年代末 Burroughs 由 DEC VAX 8800 接替，而当时系里已有自购微机，最早是 1980 年代初的 ABC 与 MikroMikko；FUNET 接入 Internet 后对外联系也更便利。",
    "A 段是“从主机教学”的完整证据链：集中采购、共享主机、机型更替；教学语言随主机而定，这正是 4.1.2 课程条件之前的形态。",
    "引文 B：教学语言由所用主机决定（1960-70 年代为 FORTRAN、Extended Algol 与 COBOL）；系里自始自研教学科研软件（MIX 模拟器与 MIXAL 解释器、虚拟小型机系统 MOPO）；1980 年代获赠 AT&T 3B2，带来 Unix 操作系统与 C 语言；该系在 Unix 方面最著名的成果是学生托瓦兹于 1990 年代初开发的 Linux。",
    "B 段把“新机引进”落在 3B2 上：不是又一台主机，而是随机器进来的操作系统与语言——Unix 与 C。硬件的更替因此同时是软件环境的更替。",
    "两条合起来支持 thesis 的“时点与课程对应”：主机时代（FORTRAN／Algol／COBOL）、3B2 与 VAX 时代（Unix／C）、1993-94 年课程目录（C 与 UNIX 网络），三个时点首尾相接。",
    "辨析之一：系史页没有给 3B2 的确切年份，只说“1980 年代”；把它当作 Unix 进入教学的时点，只能精确到十年，不能精确到年。",
    "辨析之二：“捐赠”是关键细节：3B2 不是采购来的，是受赠；设备来源决定引进节奏不受预算周期约束，也解释了为何系里能先于集中采购体系用上 Unix。",
    "辨析之三：VAX 8800 接替 Burroughs 在 1980 年代末，与 3B2 受赠同期；两台机器一新一旧、一大一小，共同构成“主机教学到新机引进”的过渡期。",
    "与 4.1.2 的分工：4.1.2 记课程内容（C、UNIX 网络），本节记这些课程赖以存在的机器条件；课程是“学什么”，机器是“在哪学”。",
    "与 4.1.4 的呼应：自购微机（ABC、MikroMikko）出现在 1980 年代初，说明“个人买得起计算机”在芬兰已具可能；4.1.4 记学生资助与此的关联。",
    "限度：系史页只说机器型号与年代，不给配置、数量与用途；3B2 装了什么系统版本、开放给哪些课程，文本不载。",
    "另一条限度：Linux 的记载只有一句“学生托瓦兹于 1990 年代初开发”，系史页不提供开发过程的任何细节；本节只把它当作“Unix 教学环境”的成果证据，不引申为 Linux 史。",
    "小结：教学用机的更替在系史页上可证三个时点——主机时代（集中采购、FORTRAN／Algol／COBOL）、1980 年代（3B2 与 VAX、Unix／C）、1990 年代初（Linux 作为 Unix 环境的产物）；3B2 的确切年份与配置须另证。",
    "从史学看，机器史容易被写成型号年表；本节的写法是把型号放回课程与语言：机器换了，教的语言跟着换，这才是“教学用机”四字的含义。",
    "本节至此为止。",
]

P414 = [
    "4.1.4 问学生资助制度如何影响购机可能。两份校方文本给出“暑期打工”与“学业拖慢”两侧事实。",
    "引文 A：取得 B.Sc. 须 120 学分单位，M.Sc. 须 160 单位加论文；一单位约合一周（40 小时）；学生通常秋季注册 12 单位、春季 15 单位，暑期另可修 8-10 单位；然而多数学生暑期进产业打工以获取数据处理实践经验并挣钱，系里实即如此建议；正常学生每年应得 27 单位，特别勤勉的全日制学生 40 单位；学生间的学习效率差异相当大。",
    "A 段把资助问题写成时间分配问题：暑期既能修课（8-10 单位）又能打工挣钱，二者竞争同一段时间；系里建议打工，等于承认“挣钱”是学业的组成部分。",
    "引文 B：系每年招 200 名计算机主修生，按全国学生考试排名录取；完成硕士学位（五年制）的人数 1991 年 35 人、1992 年 27 人、1993 年 37 人；硕士学习时长五到八年；许多学生进产业打工，拖慢甚至中断学业；相当多的学生在掌握基础后转学到赫尔辛基理工大学或其他院校。",
    "B 段给出资助问题的后果面：学习时长五到八年、打工拖慢学业、转学频发；招生 200 人与毕业 27-37 人之间的落差，是制度性流失的量化痕迹。",
    "两条合起来支持 thesis 的“资助制度影响购机可能”：打工挣钱既是生活费来源，也构成购机资金来源；而打工占用的时间又拖慢学业——购机可能由此与学业节奏绑定。",
    "辨析之一：文本没有直接说“打工是为了买计算机”。这是本节的推论，不是史料断言；可证的只是“打工挣钱”与“个人微机在 1980 年代初已进入家庭购买力”两个事实并存（后者见 4.1.3 引文）。",
    "辨析之二：27 单位／年与 40 单位／年的差距，正是“资助—学业”张力的量化：按 160 单位计，27 单位／年需约六年，40 单位／年只需四年，恰与“五到八年”的学习时长对应。",
    "辨析之三：转学赫尔辛基理工大学者“相当多”，说明该校的计算机教育在制度上不是封闭管道；学生用脚投票，也是资助与课程条件共同作用的结果。",
    "与 4.1.1 的分工：4.1.1 记学制的正式框架（学位、学分、学期），本节记框架内的个人节奏——打工、拖慢、转学，都是框架允许但未规定的路径。",
    "与 4.2 的呼应：托瓦兹 1988 年入学、1991 年购机，其购机资金来源若为打工或贷款，正落在此节的制度面上；但具体到个人的资金构成，须由传记或访谈补证，本节不代填。",
    "限度：两份文本都不给学费、贷款与补贴的数额；“资助制度”的具体构成（国家助学贷款、住房补贴、打工收入各占多少）须另找芬兰教育制度文献。",
    "另一条限度：1991-93 年的毕业数是 1994 年文本回溯所记，与 1988 年入学的那一届不对应；引用时须注意这是“制度产出”而非“个人经历”。",
    "小结：学生资助与购机可能的关联，文本层面可证“暑期打工挣钱”与“学业被拖慢”两侧；购机资金的具体构成属推论，须由个人史料补证。",
    "从史学看，把资助写成时间分配，比写成“经济困难”更有分析力：时间是可分的，打工、修课、写代码各占多少，决定了个人能走多快。",
    "本节至此为止。",
]

P416 = [
    "4.1.6 问学制叙述以什么为出处，出处的层级如何。两份校方文本——系史页与 1994 年系况介绍——给出建系与学位制度两条记载。",
    "引文 A：1965 年秋大学计算中心指导委员会提议设立计算机教席；因 1967 年政府预算列入该职位，校务会议于 1966 年 12 月 14 日决定设立计算机科学系（tietojenkäsittelyoppi）；首批课程于 1967 年秋开出，从头主持教席的 Martti Tienari 于 1969 年被任命为第一任计算机科学教授。",
    "A 段是“校方出处”的典型样本：日期（1966 年 12 月 14 日）、机构（校务会议）、职位（教席）、人名（Tienari）四件俱全，且以系史页为出处——这是校方自述，不是第三方研究。",
    "引文 B：芬兰有两个研究生学位：Ph.Lic.（3 年）与 Ph.D.（4 年），后者质量要求更高，两者都建立在 M.Sc.（5 年）之上；产业界对硕士毕业生的高需求抬高了薪资，这一事实阻碍了博士教育；该系 1991-93 三年间授予五个博士学位与八个 Ph.Lic. 学位。",
    "B 段把学位制度写成层级：M.Sc.（5 年）→ Ph.Lic.（3 年）→ Ph.D.（4 年）；三年 5 个博士、8 个副博士的产出，量化了“博士教育受阻”的判断。",
    "两条合起来支持 thesis 的“校方出处”：建系日期与学位层级都出自校方自述文本，出处层级为 L3（公开文献记载），与全卷其他小节一致。",
    "辨析之一：校方自述有其立场——系史页写于 2010 年前后，回溯 1960 年代，日期与人名可信度高，但“首创”“第一”之类的评价性表述须与坦佩雷大学（1965 年首设）对照，不能单独引为定论。",
    "辨析之二：1994 年系况介绍给的是“当时”的学位结构（3＋4 年研究生），这与博洛尼亚改革之后的芬兰学制不同；引用时须限定在 1990 年代初。",
    "辨析之三：5 个博士与 8 个副博士是“三年合计”，年均不足 2 个博士；这一产出水平与“招生 200 人、毕业 27-37 人”的硕士规模形成对照，说明博士教育的瓶颈在资助与产业吸力，不在生源。",
    "与 4.1.1 的分工：4.1.1 记学制框架的“应然”（学位、学分、学期），本节记框架的“出处”（谁记载、记载到哪一层）；两者一为制度内容，一为史料层级。",
    "与 4.1.4 的呼应：产业高薪“阻碍博士教育”与 4.1.4 的“打工拖慢学业”同源——都是劳动力市场对学业的虹吸；两条文本互相印证。",
    "限度：系史页与系况介绍都是系方自述，缺少大学中央档案（校务会议记录原件）的对照；1966 年 12 月 14 日这一日期若要升为一手档案级证据，须查赫尔辛基大学档案馆。",
    "另一条限度：两份文本都没有课程表与考试章程的原始文件；学制的“法定文本”（学位章程、课程大纲）尚未入库，本节只能引系方转述。",
    "小结：学制叙述的校方出处，文本层面可证两条——建系（1966 年 12 月 14 日，校务会议决定）与学位层级（M.Sc. 5 年→Ph.Lic. 3 年→Ph.D. 4 年，1991-93 年 5 博 8 副博）；一手档案与学位章程须另证。",
    "从史学看，出处的层级决定了叙述的强度：系史页能支持“何时建系”，不能支持“为何建系”；能把日期写死，不能把动机写死。",
    "本节至此为止。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-12 V17 补证批 b093）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第17卷-Minix 的世界：一间教室、一位作者与一所大学（1987–1991）\第4章-芬兰大学制度与 Linus Torvalds\4.1-芬兰大学制度与赫尔辛基学制"


def write2(path, sub, sec, title, thesis, note, paras, quotes, blocks):
    fm = ("---\nstatus: filled\nvolume: 17\nchapter: 4\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + "\n\n".join(qlines(q) for q in quotes) + "\n\n"
         + "\n".join(blocks) + "\n")
    s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk412 = [block("11570", b6224, "CL-RM-%d" % cmin, "1994 课程目录：Programming in C（ANSI-C 与 UNIX 系统接口）。", SRC70),
          block("11570", b6226, "CL-RM-%d" % (cmin + 1), "1994 课程目录：UNIX Networking（UNIX 环境协议与分布式应用）。", SRC70)]
blk413 = [block("11577", b6316, "CL-RM-%d" % (cmin + 2), "系史页：主机时代机型更替与自购微机。", SRC77),
          block("11577", b6317, "CL-RM-%d" % (cmin + 3), "系史页：教学语言随主机、AT&T 3B2 捐赠与 Linux。", SRC77)]
blk414 = [block("11571", b6265, "CL-RM-%d" % (cmin + 4), "1994 教育计划：学分结构、暑期打工与 27 单位／年。", SRC71),
          block("11572", b6292, "CL-RM-%d" % (cmin + 5), "1994 系况介绍：1991-93 硕士毕业数与学习时长。", SRC72)]
blk416 = [block("11577", b6309, "CL-RM-%d" % (cmin + 6), "系史页：1966-12-14 设系与首任教授。", SRC77),
          block("11572", b6293, "CL-RM-%d" % (cmin + 7), "1994 系况介绍：研究生学位层级与 1991-93 学位产出。", SRC72)]

write2(BASE + r"\4.1.2-赫尔辛基大学的计算机教育.md",
       "4.1.2", "4.1", "赫尔辛基大学的计算机教育",
       "该校计算机教育的课程条件，条件的描述以校史与回忆为据。",
       "2026-12-12 g6-b093 以 1994 年系况介绍课程目录（ref 11570，L3）填充；C 与 UNIX 网络两门课程有据，修读情况与 1988 年课程面貌须另证",
       P412, [q1, q2], blk412)

write2(BASE + r"\4.1.3-从主机教学到新机引进.md",
       "4.1.3", "4.1", "从主机教学到新机引进",
       "教学用机从主机转向新平台，引进的时点与课程对应。",
       "2026-12-12 g6-b093 以系史页（ref 11577，L3）填充；主机更替与 3B2 受赠有据，3B2 确切年份与配置未载",
       P413, [q3, q4], blk413)

write2(BASE + r"\4.1.4-学生资助与购机可能.md",
       "4.1.4", "4.1", "学生资助与购机可能",
       "学生资助制度影响购机可能，条件的关联见当事人回忆。",
       "2026-12-12 g6-b093 以 1994 教育计划与系况介绍（ref 11571／11572，L3）填充；暑期打工与学业拖慢有据，购机资金构成属推论",
       P414, [q5, q6], blk414)

write2(BASE + r"\4.1.6-学制叙述的校方出处.md",
       "4.1.6", "4.1", "学制叙述的校方出处",
       "学制叙述以校方资料为出处，出处的层级与全卷一致。",
       "2026-12-12 g6-b093 以系史页与 1994 系况介绍（ref 11577／11572，L3）填充；建系日期与学位层级有据，一手档案与学位章程须另证",
       P416, [q7, q8], blk416)

c.close()
r.close()
print("S3 完成：evidence 8、claim 8、md 4")
