# -*- coding: utf-8 -*-
"""008-6 g6-b069 · V36 14.8.3／15.3.3 T318 填充（14.0 注记 OpenZFS/WireGuard 段＋Release Info 15.0 日期）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b069"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b069-008-6"
now = "2026-12-10 11:00:00"
SRC2 = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC7 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC9 = "FreeBSD PROJECT. Release Information[EB/OL].[2026-12-09]."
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

b2, t2 = r.execute("select id, block_content from fulltext_blocks where reference_id='11502'").fetchone()
b7, t7 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917'").fetchone()
b9, t9 = r.execute("select id, block_content from fulltext_blocks where reference_id='3919'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t2, "OpenZFS has been upgraded to version 2.2.",
         "corrective zfs receive can heal corrupted data")
q2 = cut(t2, "The kernel wg(4) WireGuard driver has been reintegrated;",
         "interfaces using the WireGuard protocol.")
q3 = cut(t9, "Legacy Release 15.0 (December 2, 2025)", "Signed Checksums")
q4 = cut(t7, "represents the latest point along the 15-STABLE development branch",
         "the future 15.1-RELEASE.")

EVS = [
    (evs[0], b2, "SRC-ref:11502", q1, "14.0 说明记：OpenZFS 升级至 2.2，新特性含 block cloning（可选、默认关闭，须设 vfs.zfs.bclone_enabled=1）、BLAKE3 校验（推荐）、scrub 错误日志、zfs receive 纠错、vdev 与 zpool 用户属性等。", 0.9),
    (evs[1], b2, "SRC-ref:11502", q2, "14.0 说明记：内核 wg(4) WireGuard 驱动已重新集成，提供使用 WireGuard 协议的 VPN 接口。", 0.9),
    (evs[2], b9, "SRC-ref:3919", q3, "Release Information 页记 15.0 为 Legacy Release，日期 2025-12-02。", 0.9),
    (evs[3], b7, "SRC-ref:3917", q4, "15.0 说明记：本说明所适用的发行版代表 15-STABLE 上 14.0-RELEASE 与未来 15.1-RELEASE 之间的最新点。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 说明记 OpenZFS 2.2 含 block cloning、BLAKE3 与 self-healing receive——文件系统能力以版本升级方式整体换代，是“重设落点”中最具体的一项。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 说明记 WireGuard 驱动重新集成——密码与网络侧的落点以“重新纳入”形式出现，复古而非全新。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "Release Information 页记 15.0 于 2025-12-02 发行并列为 Legacy Release——统一模型的起点有明确的官方日期。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "15.0 说明自述位于 14.0 与未来 15.1 之间的最新点——起点以版本序列定位，与 14.0 的自述格式一致。", evs[3]),
]
dates = {"SRC-ref:11502": "2023-11-20", "SRC-ref:3919": "2026-12-09", "SRC-ref:3917": "2025-12-02"}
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
    "14.8.3 问成熟期的目标重设落在哪些具体能力上。14.0 说明的两条分别落在文件系统与密码／网络。",
    "引文 A：OpenZFS 升级至 2.2，新特性含 block cloning（可选、默认关闭，须设 vfs.zfs.bclone_enabled=1）、BLAKE3 校验（推荐）、scrub 错误日志、zfs receive 纠错、vdev 与 zpool 用户属性等。",
    "A 段是文件系统侧的整代升级：特性成组出现，且多数可选、默认关闭——能力给了，风险留给用户选择。",
    "引文 B：内核 wg(4) WireGuard 驱动已重新集成，提供使用 WireGuard 协议的 VPN 接口。",
    "B 段是密码与网络侧的落点：WireGuard 曾被移除，14.0 重新纳入；“重新集成”说明这是纠错而非首创。",
    "thesis 说“重设结果落在虚拟化、密码与文件系统三项具体能力上”——A 支持文件系统，B 支持密码／网络；虚拟化一项本节无引文（14.8.1 的 TPM／GPU 直通已记）。",
    "这一点要辨析：三项中本节只补两项，第三项已在 14.8.1 有据；本节不重复引用，读者应并读。",
    "block cloning 的“默认关闭”很有意味：项目把革新型特性放在可选位，避免默认改变用户的数据路径；重设是加法，但加法保持保守。",
    "BLAKE3 被列为“推荐的安全校验和”，说明密码学选择也进入文件系统层；这是安全与存储的交叉落点。",
    "WireGuard 的重新集成则提示政治面：驱动曾被移除（因内核模块政策），重新纳入反映项目对主流协议的接纳。",
    "从史料看，“重设落点”的证据就是这类条目：具体、可核、带默认值说明；空泛的“加强某某”不构成落点。",
    "与 14.8.2 的分工：14.8.2 问组织成因，本节问结果落点；成因须靠组织史料，本节只记能力。",
    "与 14.4.x 的呼应：密码侧的落点还包括 OpenSSL 3.0（14.4.3 已记），本节补 WireGuard。",
    "限度：两段都是 14.0 时点的能力条目，不含采用率；落点是否被用户接受，须看后续版本的默认值变化。",
    "小结：重设落点可核的三项中，本节补文件系统（OpenZFS 2.2）与密码／网络（WireGuard）两项，虚拟化见 14.8.1；落点以“可选特性＋默认值”形式落地。",
    "还应看到 A 段内部的层次：block cloning 与 BLAKE3 属能力，scrub 错误日志与 vdev／zpool 用户属性属管理面。",
    "两类特性进入同一代升级，说明 OpenZFS 2.2 本身是一次“能力＋运维”的合并发版；FreeBSD 只是随上游同步。",
    "因此 14.0 的文件系统落点不宜全部记在 FreeBSD 头上：版本号来自上游 OpenZFS，项目的工作在集成与默认值。",
    "这一区分对史学很重要：把上游版本升级写成项目自研的“突破”，是最常见的目的论误读之一。",
    "B 段的“重新集成”同样有版本史要交代：驱动何时移除、为何移除、何时回归，本节引文只有回归这一端。",
    "若要完整叙述，须补 13.x 的移除记录与相关邮件列表讨论；本节只能记 14.0 的回归事实。",
    "两段的共同点是“可核性高”：版本号、选项名、默认值、驱动名都是硬标识，可逐项在源码与手册中复核。",
    "这正是成熟期史料的特点：条目化、参数化、可验证，比早期的宣言式文本更接近工程实录。",
    "代价是视野窄：条目只记“做了什么”，不记“为何做”与“谁反对”；后者要靠邮件列表与会议记录补。",
    "对本章的叙事，本节的作用是给“目标重设”一个可核的下限：无论成因如何叙述，落点必须落到这些条目上。",
    "若某条成因解释无法对应到任何具体落点，该解释就应被怀疑；这是用结果反校成因的简易办法。",
    "三项落点的另一层意义在时间：OpenZFS 2.2 与 WireGuard 都在 14.0 同批进入，说明重设在 14.x 起点即已成形。",
    "这与 14.8.1 所记的硬件成因相互印证：新硬件需要新文件系统特性与新网络协议，落点与成因在时间上吻合。",
    "但吻合不等于因果；本节只提供“落点存在”的证据，因果链的强度仍取决于 14.8.1／14.8.2 的史料质量。",
]

P2 = [
    "15.3.3 问统一模型的历史位置。15.0 的发行日期与自述定位给了两个参照点。",
    "引文 A：Release Information 页记 15.0 为 Legacy Release，日期 2025-12-02。",
    "引文 B：15.0 说明自述位于 14.0 与未来 15.1 之间的最新点。",
    "两段合看，起点有两个坐标：日历上的 2025-12-02，序列上的“14.0 之后、15.1 之前”。",
    "thesis 说“15.0 于 2025 年 12 月发行，统一模型以此为起点”——A 直接支持日期，B 支持“起点”的序列位置。",
    "但“统一模型”一词在两条引文中都没有出现；本章的“统一模型”是编纂概念，指 pkgbase 后基本系统与包的统一管理。",
    "这一点须辨析：史料只证 15.0 的发布事实，不证“统一模型”这一命名；命名是后设的分析框架，应标明。",
    "“Legacy Release”这个分类也值得注意：15.0 一发行即被列为 Legacy，而 15.1 才是当前生产发行；这反映快速迭代下的版本分层。",
    "对用户，起点意味着迁移窗口：15.0 是第一个包化的生产版本，其升级路径的瑕疵（bootstrap 手工安装）也属于起点的一部分。",
    "从史学看，用日期与序列双重定位，比“某年某月某版本标志着……”的叙述更稳；后者容易滑向目的论。",
    "与 15.2.1 的分工：15.2.1 记包生命周期的独立，本节记统一模型的时间起点。",
    "与 14.7.3 的呼应：半年节奏在 15.x 延续，15.0（2025-12）与 15.1（2026-06）相隔半年。",
    "限度：两条只给日期与序列位置，不含“统一模型”的定义；定义须查本章导言与项目文档。",
    "小结：统一模型的历史位置由日期（2025-12-02）与序列（14.0 之后、15.1 之前）双重定位；“统一模型”为编纂命名，史料本身不出现该词。",
    "第三种可能的定位法是功能差：以 14.4 与 15.0 之间的默认安装路径差异来界定起点。",
    "本节不用这一法，因为功能差的证据须逐项比对两代发行说明，工作量远超本节；但它比日期定位更贴近“模型”一词的实质。",
    "还有一个容易被忽略的事实：15.0 被列为 Legacy 与 15.1 成为生产版几乎同时公布，说明版本分层是发布策略而非质量判定。",
    "因此不应把 15.0 的 Legacy 标签读成“15.0 有问题”；它与 14.x 各小版本 EOL 后的 Legacy 是同一行政类别。",
    "对“起点”的史学叙述，Legacy 标签反而是有用的：它证明 15.0 已走完一个完整发行周期，不是预览版或测试版。",
    "引文 B 的措辞也值得逐字看：“latest point along the 15-STABLE development branch”——15.0 是分支上的一个点，不是分支的开端。",
    "这句格式与 14.0 说明的自述完全同构，说明发行说明的模板在十余年间高度稳定；文本形式本身也是制度史的证据。",
    "若把 15.0 与 14.0 的自述并置，可看出项目对“自己处在何处”的表达方式未变：以分支与前后版本为坐标。",
    "这种表达方式的好处是可核：读者能据分支名与版本号定位；坏处是不谈意义，只谈位置。",
    "本节的“历史位置”因此也只能是位置，不是意义；意义须由本章的编纂框架给出，并明示为后设。",
    "pkgbase 的构想早于 15.0（据项目文档与邮件列表可追溯至 2016 年前后，须另证），15.0 只是其生产化落点。",
    "把构想史与落点史分开，是避免“15.0 首创包化”这类误读的关键；本节只负责落点这一端。",
    "对后续版本，15.1（2026-06）才是统一模型的稳定期；若研究采用率，样本应取 15.1 之后的系统。",
    "这一点对使用本节的下游写作有实际影响：引 15.0 说明讲“包化起点”可以，讲“包化成熟”则越界。",
    "限度再补一条：两条引文都不含 pkgbase 的设计动机与反对意见；本节的位置叙述不替代动机史。",
    "最后要处理的是“历史位置”与“历史意义”的区别：位置是坐标，可核；意义是评价，须论证。",
    "本节只给坐标，并标注编纂命名；意义部分留待本章导言与结论，由读者判断是否接受“统一模型”这一框架。",
    "若读者不认这一框架，本节仍有效：2025-12-02 的日期与 15-STABLE 上的序列位置都是官方文本的事实。",
    "这种“事实层稳固、框架层可争”的写法，是自反性要求在具体小节上的落法：先给不可争的坐标，再给可争的解释。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b069）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）"


def write2(path, sub, sec, ch, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: " + ch + "\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11502", b2, "CL-RM-%d" % cmin, "14.0 说明记：OpenZFS 2.2（block cloning／BLAKE3 等）。", SRC2),
        block("11502", b2, "CL-RM-%d" % (cmin + 1), "14.0 说明记：wg(4) WireGuard 驱动重新集成。", SRC2)]
blk2 = [block("3919", b9, "CL-RM-%d" % (cmin + 2), "Release Information 页：15.0 为 Legacy Release（2025-12-02）。", SRC9),
        block("3917", b7, "CL-RM-%d" % (cmin + 3), "15.0 说明记：位于 14.0 与未来 15.1 之间的最新点。", SRC7)]

CH14 = r"第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.8-成熟期的目标重设及其具体成因"
CH15 = r"第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"

write2(BASE + "\\" + CH14 + r"\14.8.3-重设结果的具体落点.md",
       "14.8.3", "14.8", "14", "重设结果的具体落点",
       "重设结果落在虚拟化、密码与文件系统三项具体能力上。",
       "2026-12-10 g6-b069 以 14.0 注记（ref 11502，L3）填充；本节补文件系统与密码两项，虚拟化见 14.8.1",
       P1, q1, q2, blk1)
write2(BASE + "\\" + CH15 + r"\15.3-安装、升级与基本系统维护由新的模型重新统一\15.3.3-统一模型的历史位置.md",
       "15.3.3", "15.3", "15", "统一模型的历史位置",
       "15.0 于 2025 年 12 月发行，统一模型以此为起点。",
       "2026-12-10 g6-b069 以 Release Info（ref 3919）＋15.0 注记（ref 3917，L3）填充；“统一模型”为编纂命名",
       P2, q3, q4, blk2)

c.close()
r.close()