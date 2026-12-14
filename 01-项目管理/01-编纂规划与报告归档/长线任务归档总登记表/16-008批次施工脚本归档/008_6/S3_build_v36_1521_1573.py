# -*- coding: utf-8 -*-
"""008-6 g6-b066 · V36 15.2.1／15.7.3 T318 填充（15.0 注记 ref 3917 包化段＋14.0 注记 ref 11502 Ports 段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b066"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b066-008-6"
now = "2026-12-10 08:00:00"
SRC17 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC02 = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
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
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 5)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(4):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

b17, t7 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917'").fetchone()
b02, t2 = r.execute("select id, block_content from fulltext_blocks where reference_id='11502'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t7, "Packaged base system installations require either manually copying",
         "official release base system packages.")
q2 = cut(t7, "Both methods require the FreeBSD-base repository to be enabled afterwards.",
         "enabled afterwards.")
q3 = cut(t2, "Ports will not include support for deprecated 32-bit platforms for FreeBSD 15.0 and later releases.",
         "for deprecated 32-bit platforms.")
q4 = cut(t2, "The FreeBSD stable/14 and earlier branches will retain existing 32-bit kernel and world support.",
         "as long as those branches are supported by the ports system.")

EVS = [
    (evs[0], b17, "SRC-ref:3917", q1, "15.0 说明记：打包的基本系统安装须从 15.0-RELEASE 标签的源码树检出中手工复制所需文件，或强制安装官方发行基本系统包中的 FreeBSD-pkg-bootstrap 包。", 0.9),
    (evs[1], b17, "SRC-ref:3917", q2, "15.0 说明记：上述两种方法事后都须启用 FreeBSD-base 包仓库。", 0.9),
    (evs[2], b02, "SRC-ref:11502", q3, "14.0 说明记：15.0 及后续发行不再为弃用的 32 位平台提供二进制包或从 ports 构建包的支持。", 0.9),
    (evs[3], b02, "SRC-ref:11502", q4, "14.0 说明记：stable/14 及更早分支保留既有 32 位内核与 world 支持；ports 亦保留为 32 位系统构建 port 与包的支持，只要这些分支仍受 ports 系统支持。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 说明记打包的基本系统安装须以源码树文件或 FreeBSD-pkg-bootstrap 包完成——基本系统已可经包路径安装，发行版与其包的获取方式分离。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "15.0 说明记两种方法事后均须启用 FreeBSD-base 仓库——基本系统包有独立仓库名与启用步骤，包生命周期因此与发行版解耦的第一步落在仓库配置上。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记 15.0 及后续发行不再为弃用 32 位平台提供二进制包与 ports 构建支持——平台退出连带包仓库停供，生态面按平台逐项清理。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记 stable/14 及更早分支保留 32 位内核、world 与 ports 构建支持（只要分支受 ports 支持）——缓冲期把生态连带延后到分支 EOL。", evs[3]),
]
dates = {"SRC-ref:3917": "2025-12-02", "SRC-ref:11502": "2023-11-20"}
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

P1 = [
    "15.2.1 问基本系统包是否拥有独立生命周期。15.0 说明的“从包升级”一节给了两条操作证据。",
    "引文 A：打包的基本系统安装须从 15.0-RELEASE 标签的源码树检出中手工复制所需文件，或强制安装官方发行基本系统包里的 FreeBSD-pkg-bootstrap 包。",
    "A 段说明基本系统已经以“包”的形式存在：安装与升级可以走 pkg 路径，不再只有 release 介质一条路。",
    "引文 B：两种方法事后都须启用 FreeBSD-base 包仓库。",
    "B 段是关键：基本系统包有自己的仓库名（FreeBSD-base）与启用步骤；仓库独立，包的发布节奏才可能与发行版分离。",
    "thesis 说“基本系统包拥有独立生命周期，发布节奏不再与发行版同锁”——两段支持“独立包路径”，但“节奏不同锁”须靠仓库策略的后文与发布日期序列佐证。",
    "这一点要辨析：15.0 说明的这两段只证“包可独立安装与升级”，未证“包比发行版更频繁更新”；后者要看 pkgbase 仓库的更新记录。",
    "从工程看，仓库独立是解耦的前提：FreeBSD-base 与 FreeBSD（ports）两个仓库各自有签名与镜像，更新策略可以不同。",
    "pkg-bootstrap 的存在还说明引导问题：新装系统要从某处获得 pkg 工具本身；bootstrap 包是其答案，这也把基本系统的自举纳入包体系。",
    "“手工复制文件”与“强制安装 bootstrap”两种方法并列，反映 15.0 时点的过渡状态：基础设施尚未完全就绪，官方给了两条路径。",
    "对用户，包路径的好处在可回滚、可审计：每个包有版本与校验；传统 releng 介质做不到这一点。",
    "与 15.2.2 的分工：15.2.2 记季度／最新两套仓库的策略，本节记基本系统包的独立安装路径。",
    "与 15.1.x 的呼应：pkgbase 的构想更早提出，15.0 是其首批落地版本。",
    "限度：两段都是升级操作说明，不含仓库更新频率；节奏是否独立须查仓库记录。",
    "小结：基本系统包以 FreeBSD-base 独立仓库分发，可用源码树文件或 bootstrap 包安装；包路径独立成立，“节奏不同锁”须另证。",
]

P2 = [
    "15.7.3 问平台退出如何连带生态。14.0 与 15.0 的两段把连带的两端都写了出来。",
    "引文 A：15.0 及后续发行不再为弃用的 32 位平台提供二进制包或从 ports 构建包的支持。",
    "引文 B：stable/14 及更早分支保留 32 位内核与 world 支持；ports 也保留为 32 位构建 port 与包的支持，只要分支仍受 ports 系统支持。",
    "两段合看，连带的方向很清楚：新发行停供、旧分支维持；生态清理不是一刀切，而是随分支寿命延后。",
    "thesis 说“退出连带影响包仓库与第三方软件，连带面按平台逐项清理”——A 支持“包仓库受影响”，B 支持“清理有时序”。",
    "“逐项”一词的证据在 A 段的枚举：二进制包与 ports 构建是两项，分开陈述；不同生态面的处置不同。",
    "为什么 ports 的连带比基本系统更重？因为 ports 的维护者分散，平台一退役，每个 port 都要判断是否仍可构建；工作量落在志愿者身上。",
    "B 段的限定“只要这些分支仍受 ports 系统支持”也值得记：ports 的支持政策可以提前结束缓冲，生态连带的终点由 ports 决定，不由基本系统决定。",
    "从时间线看，14.0（2023-11）预告、15.0（2025-12）执行，中间两年正是生态迁移的窗口。",
    "对用户，连带意味着“系统能跑”不等于“软件能装”：基本系统兼容模式仍在，但新的包不再提供；迁移压力落在软件层。",
    "对史学读者，这类段落是研究“退出成本”的好材料：退出不止删代码，还要处理仓库、构建与志愿维护者。",
    "与 15.9.2 的分工：15.9.2 记退役的判据与时程，本节记退役的生态后果。",
    "与 14.1.x／14.3.x 的呼应：14.x 记平台集合与缓冲，本节记缓冲耗尽后的生态面。",
    "限度：两段只覆盖 32 位平台一类退出；其他退出（驱动、库）的生态连带须另证。",
    "小结：退出的生态连带＝新发行停供（二进制包＋ports 构建两项）＋旧分支维持（至分支 EOL 或 ports 政策变更）；连带按平台逐项处置。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b066）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 15\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3917", b17, "CL-RM-%d" % cmin, "15.0 说明记：打包基本系统安装须源码树文件或 bootstrap 包。", SRC17),
        block("3917", b17, "CL-RM-%d" % (cmin + 1), "15.0 说明记：两种方法均须启用 FreeBSD-base 仓库。", SRC17)]
blk2 = [block("11502", b02, "CL-RM-%d" % (cmin + 2), "14.0 说明记：15.0 起弃用 32 位平台无二进制包与 ports 构建。", SRC02),
        block("11502", b02, "CL-RM-%d" % (cmin + 3), "14.0 说明记：stable/14 及更早保留 32 位支持至分支受 ports 支持。", SRC02)]

write2(BASE + r"\15.2-基本系统首次拥有独立的软件包生命周期\15.2.1-包生命周期的独立性.md",
       "15.2.1", "15.2", "包生命周期的独立性",
       "基本系统包拥有独立生命周期，发布节奏不再与发行版同锁。",
       "2026-12-10 g6-b066 以 15.0 注记（ref 3917，L3）填充；包路径独立成立，节奏不同锁须另证",
       P1, q1, q2, blk1)
write2(BASE + r"\15.7-传统 32 位系统退出主体平台体系\15.7.3-退出与生态的连带.md",
       "15.7.3", "15.7", "退出与生态的连带",
       "退出连带影响包仓库与第三方软件，连带面按平台逐项清理。",
       "2026-12-10 g6-b066 以 14.0 注记（ref 11502，L3）填充；停供两项＋旧分支维持至 ports 政策",
       P2, q3, q4, blk2)

c.close()
r.close()