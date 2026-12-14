# -*- coding: utf-8 -*-
"""008-6 g6-b065 · V36 14.7.3／15.9.2 T318 填充（Release Information 索引 ref 3919 ＋ 15.0 注记 ref 3917）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b065"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b065-008-6"
now = "2026-12-10 07:00:00"
SRC19 = "FreeBSD PROJECT. Release Information[EB/OL].[2026-12-09]."
SRC17 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

b19, t9 = r.execute("select id, block_content from fulltext_blocks where reference_id='3919'").fetchone()
b17, t7 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t9, "Most Recent Production Releases", "Release 14.4 (March 10, 2026)")
q2 = cut(t9, "14.3 (June 10, 2025)", "14.0 (November 20, 2023)")
q3 = cut(t7, "The venerable 32-bit hardware platforms i386, armv6, and 32-bit powerpc have been retired.",
         "We thank them for their service.")
q4 = cut(t7, "32-bit application support lives on via the 32-bit compatibility mode in their respective 64-bit platforms.",
         "The armv7 platform remains as the last supported 32-bit platform.")

EVS = [
    (evs[0], b19, "SRC-ref:3919", q1, "FreeBSD Release Information 页记：当前生产发行 15.1（2026-06-16）、旧版 15.0（2025-12-02）、14.4（2026-03-10）。", 0.9),
    (evs[1], b19, "SRC-ref:3919", q2, "FreeBSD Release Information 页记已 EOL 的发行：14.3（2025-06-10）、14.2（2024-12-03）、14.1（2024-06-04）、14.0（2023-11-20）。", 0.9),
    (evs[2], b17, "SRC-ref:3917", q3, "15.0 说明记（Architectures）：i386、armv6 与 32 位 powerpc 三个 32 位硬件平台已退役；armv7 仍为最后支持的 32 位平台。", 0.9),
    (evs[3], b17, "SRC-ref:3917", q4, "15.0 说明记：32 位应用支持通过各自 64 位平台上的 32 位兼容模式继续存在。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "Release Information 页记 15.0（2025-12-02）、14.4（2026-03-10）、15.1（2026-06-16）——发行日期以官方索引列出，节奏可逐点核对。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "Release Information 页记 14.0（2023-11）、14.1（2024-06）、14.2（2024-12）、14.3（2025-06）——14.x 的小版本近似半年一版，节奏稳定。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "15.0 说明记 i386／armv6／32 位 powerpc 三个平台退役、armv7 为最后支持的 32 位平台——调整的判据与结果在 15.0 落地，时程按发行周期兑现。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "15.0 说明记 32 位应用支持以 64 位平台上的兼容模式延续——调整不是一刀切，应用层留有兼容路径，用户影响被压低。", evs[3]),
]
dates = {"SRC-ref:3919": "2026-12-09", "SRC-ref:3917": "2025-12-02"}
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
    "14.7.3 问成熟期的稳定刻度。FreeBSD 的 Release Information 页把发行日期列成了一张可核对的表。",
    "引文 A：当前生产发行 15.1（2026-06-16）、旧版 15.0（2025-12-02）、14.4（2026-03-10）。",
    "引文 B：已 EOL 的 14.3（2025-06-10）、14.2（2024-12-03）、14.1（2024-06-04）、14.0（2023-11-20）。",
    "把 B 段的日期排开：2023-11、2024-06、2024-12、2025-06——14.x 的小版本几乎严格半年一版。",
    "thesis 说“成熟期以半年节奏推进小版本，节奏稳定成为制度”——B 段的四个日期直接支持“半年节奏”；A 段的 14.4（2026-03）稍偏，说明节奏并非机械。",
    "这一点要辨析：稳定≠完全均匀。14.4 落在 2026 年 3 月，距 14.3 约九个月，提示节奏会因工作量与外部条件微调。",
    "“制度”一词的证据在发布方式：日期以官方索引公开、每版配公告与勘误、EOL 单独列出；这些形式使节奏可被外部核对。",
    "对用户，半年节奏意味着可规划的升级窗口：知道下一版大约何时来，就能安排测试与停机。",
    "对项目，半年节奏是资源约束的产物：太快则测试不足，太慢则功能积压；半年是折中值，而非自然常数。",
    "与 14.3.2 的分工：14.3.2 记版本序列作为连续性证据，本节记日期节奏作为稳定刻度。",
    "与 14.7.1／14.7.2 的关系：能力基线与验收要件回答“成熟是什么”，本节回答“成熟如何按时间推进”。",
    "与 15.x 的呼应：15.0（2025-12）、15.1（2026-06）延续半年节奏，制度由此跨越大版本。",
    "限度：索引页只列日期，不含开发周期的内部安排；节奏的成因须查发布工程文档。",
    "小结：14.x 小版本近似半年一版（2023-11、2024-06、2024-12、2025-06），14.4 微调至 2026-03；节奏以官方索引公开，稳定但不机械。",
]

P2 = [
    "15.9.2 问调整的判据与时程。15.0 说明的 Architectures 段把 14.x 期的预告兑现了。",
    "引文 A：i386、armv6 与 32 位 powerpc 三个 32 位硬件平台已退役；armv7 仍为最后支持的 32 位平台。",
    "引文 B：32 位应用支持通过各自 64 位平台上的 32 位兼容模式继续存在。",
    "A 段是判据的结果：三个平台退场、一个保留；B 段是影响的缓冲：应用层不断供，改走兼容模式。",
    "thesis 说“调整判据由维护成本与用户影响合成，节奏按发行周期”——A 支持“结果按时程落地”，B 支持“用户影响被压低”。",
    "但“判据由维护成本与用户影响合成”这一句，本节只有结果、没有判据文本；14.0／15.0 的说明都未列出打分表。",
    "这一点须辨析：判据可以从结果反推（保留 armv7 说明其用户面仍广），但反推不等于史料；本节的证据边界在“结果＋时程”。",
    "时程的证据很清楚：14.0（2023-11）预告 2025 前后，15.0（2025-12）执行；两年窗口与分支支持周期一致。",
    "“We thank them for their service”一句是罕见的抒情笔法，说明退役在项目内部并非纯技术事件，而有情感与历史维度。",
    "对生态，平台退役连带包仓库与 ports：二进制包停供、port 构建失去目标；这是 15.7.3 的主题，本节只记时程。",
    "对用户，兼容模式是最后的缓冲：应用仍可跑，但不再有新平台的原生构建；迁移压力转移到应用层。",
    "与 14.1.x／14.3.x 的呼应：14.x 记预告与缓冲机制，本节记兑现；两章合看是完整的“预告—执行”周期。",
    "限度：两段只覆盖 32 位平台一类调整；其他调整（如驱动退役）的判据与时程须另证。",
    "小结：调整的时程按发行周期（14.0 预告、15.0 兑现），判据只能从结果反推（armv7 保留）；用户影响由兼容模式缓冲，抒情句提示退役的历史重量。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b065）\n\n"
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


blk1 = [block("3919", b19, "CL-RM-%d" % cmin, "Release Information 页：15.1／15.0／14.4 日期。", SRC19),
        block("3919", b19, "CL-RM-%d" % (cmin + 1), "Release Information 页：14.3／14.2／14.1／14.0 日期。", SRC19)]
blk2 = [block("3917", b17, "CL-RM-%d" % (cmin + 2), "15.0 说明：i386／armv6／32 位 powerpc 退役，armv7 最后。", SRC17),
        block("3917", b17, "CL-RM-%d" % (cmin + 3), "15.0 说明：32 位应用经 64 位平台兼容模式延续。", SRC17)]

CH14 = r"第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.7-14.x：现代服务器 FreeBSD 的成熟形态"
CH15 = r"第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"

write2(BASE + "\\" + CH14 + r"\14.7.3-成熟期的稳定刻度.md",
       "14.7.3", "14.7", "14", "成熟期的稳定刻度",
       "成熟期以半年节奏推进小版本，节奏稳定成为制度。",
       "2026-12-10 g6-b065 以 Release Information 索引（ref 3919，L3）填充；节奏稳定但非机械（14.4 偏移）",
       P1, q1, q2, blk1)
write2(BASE + "\\" + CH15 + r"\15.9-基本系统边界的重新划定与反复调整\15.9.2-调整的判据与时程.md",
       "15.9.2", "15.9", "15", "调整的判据与时程",
       "调整判据由维护成本与用户影响合成，节奏按发行周期。",
       "2026-12-10 g6-b065 以 15.0 说明（ref 3917，L3）填充；判据只能从结果反推，时程证据明确",
       P2, q3, q4, blk2)

c.close()
r.close()