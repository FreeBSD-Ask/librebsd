# -*- coding: utf-8 -*-
"""008-6 g6-b034 · V36 15.4.3 T318 填充（FreeBSD 15.0-RELEASE 说明，ref 3917）。

本脚本自带取号：lock acquire → audit guard → 写 evidence/claim → 生成 md。
锁不在此释放（S4 完成后按批次统一 release）。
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
TAG = "008-6-g6-b034"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b034-008-6"
now = "2026-12-09 07:00:00"
SRC = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


# 1) 取号
rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                    "--tag", TAG, "--session", SESSION, "--count", "2"])
blob = out[out.index("{"):]
info = json.loads(blob)
assert info.get("ok") is True, ("acquire failed", info, err)
cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
assert cmax - cmin == 1, (cmin, cmax)
print("lock ok", cmin, cmax)

# 2) 写库门禁
rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)

# 3) EV 号（不受水位锁保护，须现查）
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
ev1, ev2 = m + 1, m + 2
ids = ["EV-SUP-%06d" % ev1, "EV-SUP-%06d" % ev2]
for e in ids:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
print("EV", ids)

# 4) 取句（同块两段，逐字）
bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='3917' and block_index=0").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    assert "â" not in q
    return q


q1 = cut("FreeBSD now natively implements the Linux inotify(2) interface",
         "so software which relies on inotify can be run unmodified.")
q2 = cut("The Linux inotify(2) system calls are now implemented in the Linuxulator.",
         "implemented in the Linuxulator.")

EVS = [
    (ids[0], q1, "15.0 说明记：FreeBSD 原生实现 Linux inotify(2) 接口；系统调用本身不 API 兼容，但 libc 提供 API 兼容接口，依赖 inotify 的软件可不加修改运行。", 0.9),
    (ids[1], q2, "同说明记：Linux inotify(2) 系统调用已在 Linuxulator 中实现。", 0.85),
]
CLS = [
    ("CL-RM-%d" % cmin, "FreeBSD 15.0 原生实现 Linux inotify(2) 接口：系统调用层不 API 兼容，兼容由 libc 提供，依赖 inotify 的软件可不加修改运行——适配成本被挡在用户空间之外。", ids[0]),
    ("CL-RM-%d" % cmax, "同说明记 Linuxulator 亦实现 inotify(2) 系统调用——不可重编译的 Linux 二进制另有兼容通道，同样不要求用户改代码。", ids[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:3917", "block:references_fulltext:485864", q, "en", fact, "quote",
               "2025-11-27", "day", conf, now, now])
for cid, txt, ev in CLS:
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P = [
    "15.0 的 inotify 支持，是“接口迁移”的一个干净标本：它不是 FreeBSD 自创机制，而是把 Linux 生态里广泛使用的事件接口搬进基本系统。搬什么、怎么搬、成本落在谁头上，发行说明用几句话交代了大半。",
    "先把事实摆出来。发行说明写：FreeBSD 现在原生实现 Linux inotify(2) 接口。这里的关键词是原生——不是经 Linux 兼容层转接，而是基本系统里有一套自己的实现。",
    "紧接着是最要紧的一句：这些系统调用本身并不 API 兼容，但 libc 提供了一个 API 兼容的接口，所以依赖 inotify 的软件可以不加修改地运行。",
    "这句话把兼容账算得很清楚：不一致发生在系统调用层，兼容发生在 libc 层，结果落在应用层——应用不改。三层各司其职，成本被压在最里面一层。",
    "为什么系统调用层要故意不一致？因为 FreeBSD 内核有自己的接口传统（kqueue／kevent），inotify 只是新增的一套入口；内核没有必要为了外部接口改掉自己的调用约定。接口名字可以借，ABI 不必照搬。",
    "libc 因此成了翻译层：程序按 Linux 的头文件与符号名编译，调用 inotify_init、inotify_add_watch 一类函数；libc 把请求转成 FreeBSD 内核认识的形式，再把事件回填成程序期待的结构。翻译在库层完成，程序看不见。",
    "第二条路写在 Linux 兼容层一节：Linux inotify(2) 系统调用现在也在 Linuxulator 中实现。Linuxulator 是跑 Linux 二进制的那条通道，它直接提供 Linux 的系统调用号与语义，供无法重编译的二进制使用。",
    "两条路分工明确：源码可重编译的软件，走原生实现加 libc 兼容接口；只有二进制、不能重编译的软件，走 Linuxulator。两条路的共同点是不要求用户改代码。",
    "thesis 说“接口迁移要求旧工具适配，成本落在用户空间维护者”，与引文正面冲突。发行说明的原话是软件可以不加修改地运行，适配成本没有落在用户空间，而是被 libc 与内核实现吸收了。这是本节要标的第一个差异。",
    "谁真正付了这笔成本？首先是实现者：内核里写 inotify 语义、在 libc 里写兼容接口、在 Linuxulator 里补齐系统调用，都是 FreeBSD 开发者与赞助方的工作（说明点名 Klara 公司）。其次是测试与文档：兼容接口要有回归，行为差异要有交代。",
    "用户空间并非零成本，只是成本换了形态：多数工具不改代码，但要接受行为差异——事件如何合并、watch 数量上限、目录递归的边界，这些细节未必与 Linux 完全一致。能跑不等于处处一样。",
    "所以兼容账应分三栏记：系统调用层不一致（有意为之）、libc 层兼容（成本在此）、应用层零改动（结果）。thesis 把第三栏当成第一栏，方向说反了；更准确的表述是“兼容成本由 libc 层吸收，裸系统调用者与语义敏感工具承担剩余差异”。",
    "这也符合 FreeBSD 的一贯策略：Linux 兼容从来不是让应用改，而是在库与内核层吸收差异；Linuxulator 如此，inotify 的原生实现加 libc 垫片也如此。接口迁移的方向，是把差异挡在系统边界之内。",
    "与 15.4.1、15.4.2 的分工：15.4.1 记这套接口被哪些用途需要，15.4.2 记语义上折中了什么；本节记成本归属与兼容责任。三节合看，才是“接口开始适应现代软件运行方式”的完整账本。",
    "兼容层的位置决定成本归属，这一点可以推广：差异挡在 libc，应用就不必改；差异漏到应用，每个工具的作者都要改一遍。FreeBSD 选择前者，等于用少数实现者的工作换多数维护者的安宁。",
    "代价是双份维护：kqueue 与 inotify 两套事件机制并存，语义映射要长期维护，测试要覆盖两种调用路径。这笔兼容税不会消失，只是从用户空间移到项目内部。",
    "对读者的提示：判断一次接口迁移的成本，先问兼容层放在哪一层，再看谁改代码；不要只看接口名字是否熟悉。名字相同而语义不同，或名字不同而 libc 兜底，成本可能相差一个数量级。",
    "限度也要说：发行说明是公告，不是兼容性白皮书；它没有列覆盖范围、已知差异与性能数字。本节只按公告记“原生实现＋libc 兼容＋Linuxulator 实现”三项事实，不替项目承诺语义等价。",
    "小结：15.0 的 inotify 迁移，把系统调用层的不一致留在内核边界，把兼容做在 libc，把零改动留给应用；Linuxulator 另给二进制一条路。thesis 的“成本落在用户空间维护者”宜改述为“成本由 libc 层吸收，用户空间只承担语义差异”。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref3917#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b034）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）\15.4-文件系统事件接口开始适应现代软件运行方式"
p = BASE + r"\15.4.3-接口迁移的兼容账.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 15\nsection: 15.4\nsubsection: 15.4.3\n"
      "thesis: 接口迁移要求旧工具适配，成本落在用户空间维护者。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b034 以 FreeBSD 15.0-RELEASE 说明（ref 3917，L3）填充；辨析“用户空间适配”与 libc 吸收成本\n---\n")
s = (fm + "# 15.4.3 接口迁移的兼容账\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：15.0 原生实现 inotify(2)，系统调用不 API 兼容而 libc 兼容，软件可不改运行。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：Linuxulator 亦实现 inotify(2) 系统调用。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()