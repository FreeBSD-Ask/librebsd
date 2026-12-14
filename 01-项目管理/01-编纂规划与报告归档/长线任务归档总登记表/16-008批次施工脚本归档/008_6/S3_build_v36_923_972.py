# -*- coding: utf-8 -*-
"""008-6 g6-b089 · V36 第 9 章 9.2.3／9.7.2 T318 填充。

源：FreeBSD 9.0-RELEASE 详细注记（ref 11550，freebsd-update）、
     FreeBSD 9.2-RELEASE 注记（ref 11552，bsdinstall HTTP）、
     FreeBSD 9.3-RELEASE 注记（ref 11543，pkg(7)／etcupdate）。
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
TAG = "008-6-g6-b089"
SESSION = "DESKTOP-M5P610N:main-b089"
BATCH = "supp-V36-b089-008-6"
now = "2026-12-12 00:20:00"
SRC1 = "FreeBSD PROJECT. FreeBSD 9.0-RELEASE detailed release notes[EB/OL].[2012-01-12]."
SRC2 = "FreeBSD PROJECT. FreeBSD 9.2-RELEASE release notes[EB/OL].[2013-09-30]."
SRC3 = "FreeBSD PROJECT. FreeBSD 9.3-RELEASE release notes[EB/OL].[2014-07-16]."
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
                        "--tag", TAG, "--session", SESSION, "--count", "4"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 3, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(4):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

blocks = {}
for rid in ("11543", "11550", "11552"):
    blocks[rid] = r.execute("select id, block_content from fulltext_blocks where reference_id=?", [rid]).fetchone()
b43, t43 = blocks["11543"]
b50, t50 = blocks["11550"]
b52, t52 = blocks["11552"]


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q
    assert "&#" not in q and "&amp;" not in q
    return q


# 9.2.3 部署完成度的判据
q1 = cut(t52, "The bsdinstall(8) installer now supports installation over HTTP.", "[ r248313 ]")
q2 = cut(t50, "The binary upgrade procedure will update unmodified userland utilities,",
         "the host being upgraded have Internet connectivity.")
# 9.7.2 部署系统的组件目录
q3 = cut(t43, "The pkg(7) package management utility has been synchronized with head/ .",
         "bootstrapping the system with pkg bootstrap .")
q4 = cut(t43, "As part of the release build, the etcupdate(8) utility will bootstrap the system,",
         "to work after the first upgrade of a system. r260891")

EVS = [
    (evs[0], b52, "SRC-ref:11552", q1, "9.2 注记记：bsdinstall 支持经 HTTP 安装。", 0.9),
    (evs[1], b50, "SRC-ref:11550", q2,
     "9.0 详细注记记：二进制升级更新未改动的用户态工具与 GENERIC 内核，freebsd-update(8) 要求主机有互联网连接。", 0.9),
    (evs[2], b43, "SRC-ref:11543", q3,
     "9.3 注记记：pkg(7) 与 head 同步，pkg bootstrap 时实施二进制包签名验证。", 0.9),
    (evs[3], b43, "SRC-ref:11543", q4,
     "9.3 注记记：发行构建中 etcupdate(8) 自举系统，使首次升级后 etcupdate 可用。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin,
     "9.2 注记记 bsdinstall 支持 HTTP 安装——部署路径不再限于介质，网络可达即可完成安装，是“可联网”判据的直接证据。", evs[0]),
    ("CL-RM-%d" % (cmin + 1),
     "9.0 详细注记记二进制升级只更新未改动件并要求联网——“可更新”由 freebsd-update 机制保证，且其前提正是联网。", evs[1]),
    ("CL-RM-%d" % (cmin + 2),
     "9.3 注记记 pkg(7) 与 head 同步并实施包签名验证——包管理成为部署系统的常设组件，签名验证决定可维护性下限。", evs[2]),
    ("CL-RM-%d" % (cmin + 3),
     "9.3 注记记 etcupdate(8) 在发行构建中自举——配置更新工具与发行件绑定，首次升级后即可用，属组件目录的制度化。", evs[3]),
]
dates = {"SRC-ref:11552": "2013-09-30", "SRC-ref:11550": "2012-01-12", "SRC-ref:11543": "2014-07-16"}
if not SKIP_DB:
    for idx, (ev, bid, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
                   dates[src], "day", conf, now, now])
    for cid, txt, ev in CLS:
        c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
          status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
          values (?,?,?,?,?,?,?,?,?,?,?)""",
                  [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
                   "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
        nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
        c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
                  [nid, cid, ev, "primary", now])

P923 = [
    "9.2.3 问“部署完成”以什么判定。9.x 的两份官方文本给出部署路径与升级路径各一条事实。",
    "引文 A：9.2 起 bsdinstall 支持经 HTTP 安装。",
    "A 段把部署的入口从介质扩展到网络：只要有可达的发行服务器，就不必先刻盘或写镜像；对无光驱、远程机房或云环境的部署，这是决定性的一条。",
    "引文 B：二进制升级更新未改动的用户态工具与未改动的 GENERIC 内核，且 freebsd-update(8) 要求主机有互联网连接。",
    "B 段给出“可更新”的机制与前提：升级只覆盖未改动件，因此本地改动不会被悄悄覆盖；而升级要求联网，联网于是从“安装时的一次需要”变成“生命周期内的持续需要”。",
    "两条合起来，支持 thesis 三项判据中的两项：“可联网”（HTTP 安装、freebsd-update 取档）与“可更新”（二进制升级路径）。",
    "第三项“可引导”在两条文本里没有直接对应句：安装成功隐含可引导，但发行说明不把它写成判据。这一项属编纂归纳，须以安装文档或启动链证据补实。",
    "辨析之一：三项判据的次序不是随意的。可引导是前提，可联网是路径，可更新是延续；发行说明恰好按“安装—升级”两段行文，把前两项与第三项拆在两个章节里。",
    "辨析之二：HTTP 安装与 freebsd-update 的联网要求，指向同一个部署假设——网络是常态而非例外。9.x 的部署叙事因此与 8.x 以前的“介质中心”不同。",
    "辨析之三：freebsd-update 只更新未改动件，这一限制既是安全设计也是判据边界：被本地改过的系统不适用二进制升级，只能走源码路径，部署完成度因此依赖“改动纪律”。",
    "与 9.2.1 的分工：9.2.1 把部署分为介质准备、安装与首次配置三段，本节给出“完成”的判定口径，不重复分段。",
    "与 9.2.2 的呼应：9.2.2 记介质与网络双通道，本节记双通道对“完成”判定的影响——网络通存在，判定即可脱离介质。",
    "限度：两条文本不给判定清单，也不给验收步骤；“三项判据”是编纂从部署实践中归纳的框架，不是发行说明的原话。",
    "另一条限度：可更新还有源码路径（/usr/src/UPDATING），本节只引二进制路径；两条路径的判定条件不同，须分列。",
    "小结：9.x 的部署完成度，文本层面可证“可联网”（HTTP 安装）与“可更新”（freebsd-update＋联网要求）；“可引导”须由安装文档补证，三项判据的整体框架属编纂归纳。",
    "从史学看，把“部署完成”写成三项可核判据，比写成“安装成功”更有分析力：它把一次动作拆成三种能力的组合，任何一项缺失都能定位。",
    "这也提示读者：发行说明是功能清单，判据是研究者的整理；把二者混同，就会把编纂框架误当成官方标准。",
    "本节至此为止。",
]

P972 = [
    "9.7.2 问部署系统由哪些组件构成。9.3 的两条发行说明给出包管理与配置更新两侧的事实。",
    "引文 A：pkg(7) 与 head 同步，并在 pkg bootstrap 时实施二进制包签名验证。",
    "A 段说明包管理已是部署系统的常设组件：bootstrap 即装包、装包即验签；签名验证把“包从哪来”变成可核问题，而不是信任问题。",
    "引文 B：发行构建中 etcupdate(8) 自举系统，使首次升级后 etcupdate 可用。",
    "B 段说明配置更新工具与发行件绑定：不是用户事后另装，而是发行构建时就把自举路径铺好；首次升级后即可用，减少了“升级后配置失配”的窗口。",
    "thesis 说“部署系统由安装器、包管理与更新工具组成，清单决定可维护性”——两条文本支持“包管理”与“更新工具”两件，安装器一件已在 9.8.1 引证（bsdinstall 进 ISO），本节不重复引文。",
    "辨析之一：组件目录不是并列清单，而是有依赖次序的链条：安装器装入基本系统，pkg 提供后续软件，etcupdate 维护配置文件；三者缺一，部署的可维护性就断一环。",
    "辨析之二：签名验证与自举机制都是“制度性组件”——它们不提供新功能，却决定组件能否被信任地替换。清单之所以决定可维护性，正因为这些制度件藏在功能件背后。",
    "辨析之三：etcupdate 的自举发生在“发行构建”阶段，而非安装阶段；这说明部署系统的边界已经延伸到发行工程，与 9.8.1 的“定义权”互为表里。",
    "与 9.5.1 的分工：9.5.1 记基本系统与包的分野，本节记部署系统内部的组件构成；前者划边界，后者列清单。",
    "与 9.1.1 的呼应：安装器换代（bsdinstall）是组件目录的第一件，本节补上其后的两件，使目录完整。",
    "限度：两条文本只给 pkg 与 etcupdate 各一条事实，未给完整清单；freebsd-update 属更新工具一类的另一支，本节未引，须与 9.2.3 合读。",
    "另一条限度：“清单决定可维护性”是编纂判断，文本不给判据；可维护性的度量（升级成功率、配置漂移率）须另找运维数据。",
    "小结：9.x 的部署系统组件目录，文本层面可证 pkg（含验签）与 etcupdate（构建期自举）两件；安装器见 9.8.1，freebsd-update 见 9.2.3，三件合起来构成“安装—装包—配置更新”的链条。",
    "从史学看，组件目录的意义在于把“部署”从一次事件变成一套可维护的结构：谁负责装入、谁负责扩展、谁负责配置，各有其工具与制度。",
    "本节至此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-12 V36 补证批 b089）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第9章-FreeBSD 9.x：重新设计“如何安装和启动一个 FreeBSD”（2012–2014）"


def write2(path, sub, sec, title, thesis, note, paras, quotes, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 9\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + "\n\n".join(qlines(q) for q in quotes) + "\n\n"
         + "\n".join(blocks) + "\n")
    s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk923 = [block("11552", b52, "CL-RM-%d" % cmin, "9.2 注记：bsdinstall 支持 HTTP 安装。", SRC2),
          block("11550", b50, "CL-RM-%d" % (cmin + 1), "9.0 详细注记：二进制升级与联网要求。", SRC1)]
blk972 = [block("11543", b43, "CL-RM-%d" % (cmin + 2), "9.3 注记：pkg(7) 与 head 同步、bootstrap 验签。", SRC3),
          block("11543", b43, "CL-RM-%d" % (cmin + 3), "9.3 注记：etcupdate 在发行构建中自举。", SRC3)]

write2(BASE + r"\9.2-从安装程序到完整部署流程\9.2.3-部署完成度的判据.md",
       "9.2.3", "9.2", "部署完成度的判据",
       "部署完成以可引导、可联网、可更新三项判定。",
       "2026-12-12 g6-b089 以 9.2 注记与 9.0 详细注记（ref 11552／11550，L3）填充；可联网与可更新有据，可引导属编纂归纳",
       P923, [q1, q2], blk923)

write2(BASE + r"\9.7-9.x：FreeBSD 从传统发行介质走向现代部署系统\9.7.2-部署系统的组件目录.md",
       "9.7.2", "9.7", "部署系统的组件目录",
       "部署系统由安装器、包管理与更新工具组成，清单决定可维护性。",
       "2026-12-12 g6-b089 以 9.3 注记（ref 11543，L3）填充；pkg 与 etcupdate 两件有据，安装器见 9.8.1、freebsd-update 见 9.2.3",
       P972, [q3, q4], blk972)

c.close()
r.close()
print("S3 完成：evidence 4、claim 4、md 2")