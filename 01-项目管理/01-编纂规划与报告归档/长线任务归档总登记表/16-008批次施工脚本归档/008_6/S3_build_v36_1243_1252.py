# -*- coding: utf-8 -*-
"""008-6 g6-b063 · V36 12.4.3／12.5.2 T318 填充（12.2／12.3 errata 与 12.0 geli 段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b063"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b063-008-6"
now = "2026-12-10 05:00:00"
SRC2 = "FreeBSD PROJECT. FreeBSD 12.2-RELEASE release notes[EB/OL].[2026-12-09]."
SRC3 = "FreeBSD PROJECT. FreeBSD 12.3-RELEASE release notes[EB/OL].[2026-12-09]."
SRC0 = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

bid14, t14 = r.execute("select id, block_content from fulltext_blocks where reference_id='11514'").fetchone()
bid15, t15 = r.execute("select id, block_content from fulltext_blocks where reference_id='11515'").fetchone()
bid0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t14, "FreeBSD-EN-19:19.loader", "UEFI Loader Memory Fragmentation")
q2 = cut(t15, "FreeBSD-EN-21:06.microcode", "Boot-time microcode loading causes a boot hang")
q3 = cut(t0, "The geli(8) utility has been updated to provide support for initializing multiple providers at once",
         "[r336659]")
q4 = cut(t0, "The geli(8) rc(8) script has been updated to include support for a new variable, geli_groups ,",
         "[r335673]")

EVS = [
    (evs[0], bid14, "SRC-ref:11514", q1, "12.2 说明的 Errata 表列 FreeBSD-EN-19:19.loader（2019-11-12），主题为 UEFI Loader Memory Fragmentation（UEFI 加载器内存碎片）。", 0.9),
    (evs[1], bid15, "SRC-ref:11515", q2, "12.3 说明的 Errata 表列 FreeBSD-EN-21:06.microcode（2021-02-24），主题为 Boot-time microcode loading causes a boot hang（引导期微码加载导致引导挂起）。", 0.9),
    (evs[2], bid0, "SRC-ref:11499", q3, "12.0 说明记：geli(8) 现支持在使用相同口令与／或密钥时一次初始化多个 provider（r336659）。", 0.9),
    (evs[3], bid0, "SRC-ref:11499", q4, "12.0 说明记：geli(8) 的 rc(8) 脚本新增变量 geli_groups，在 rc.conf 中设置后可挂接多个 provider（r335673）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.2 errata 记 UEFI 加载器内存碎片（EN-19:19.loader）——引导期错误以 errata 单列，定位对象是加载器自身而非内核。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.3 errata 记引导期微码加载导致挂起（EN-21:06.microcode）——引导期再添一类可复现的错误，定位须区分微码与内核两段。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.0 说明记 geli(8) 可一次初始化多个同口令 provider——加密卷的批量初始化把密钥管理与启动配置绑在同一批操作上。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.0 说明记 geli_groups 使 rc 脚本在启动时可挂接多个 provider——加密与启动的耦合点落在 rc 阶段的自动挂接，恢复方案须覆盖该点。", evs[3]),
]
anchor_dates = {"SRC-ref:11514": "2020-10-20", "SRC-ref:11515": "2021-12-07", "SRC-ref:11499": "2018-10-11"}
if not SKIP_DB:
    for idx, (ev, bid, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
                   anchor_dates[src], "day", conf, now, now])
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
    "12.4.3 问可编程加载器如何改变错误定位。12.2 与 12.3 的 errata 表给了两类引导期错误的实例。",
    "引文 A：EN-19:19.loader（2019-11-12），主题为 UEFI 加载器内存碎片。",
    "引文 B：EN-21:06.microcode（2021-02-24），主题为引导期微码加载导致引导挂起。",
    "两条都是 errata 单列，说明引导期错误已经复杂到需要独立编号：加载器自身的内存管理会出错，微码加载也会把系统挂在半路。",
    "thesis 说“可编程加载器改变错误定位方式，日志与断点进入引导期”——两段支持“错误面扩大、须单独处置”，但日志与断点的具体手段本节无直接引文。",
    "这一点要辨析：errata 证明“引导期错误被制度化地登记”，不证明“日志与断点已可用”；后者要靠 loader 的实现与文档另证。",
    "可编程带来的定位变化是双向的：一方面，Lua 脚本可插入检查与打印，把断点带进引导期；另一方面，解释器自身的错误也成了新的定位对象。",
    "加载器内存碎片这类错误尤其典型：它不是逻辑错误，而是资源耗尽；传统的内核日志抓不到，只能靠加载器自己的诊断手段。",
    "微码加载的挂起则说明引导期的“段”变多了：加载器、微码、内核、init 各有失败模式，定位的第一步是判断停在哪一段。",
    "从史料看，errata 主题的文字是极简的（“causes a boot hang”），但编号与日期齐全，可回查公告与补丁；这就是可核的定位材料。",
    "对用户，引导期错误最难受的是“无输出”：黑屏与挂起的区别要靠经验；这正是“日志进入引导期”的价值所在。",
    "与 12.4.1／12.4.2 的分工：12.4.1 记能力，12.4.2 记收益，本节记代价与定位。",
    "与 12.5.x 的呼应：加密与启动耦合后，引导期又多一层解锁步骤；错误定位须把这一层算进去。",
    "限度：两条 errata 主题极短，不含修复细节；定位方法的实际形态须查公告正文与 loader 文档。",
    "小结：可编程加载器使引导期错误制度化登记（errata 单列），错误面覆盖加载器、微码等多段；日志与断点的具体手段本节未直接证。",
]

P2 = [
    "12.5.2 问磁盘加密与启动如何耦合。12.0 的 geli 两条注记正好落在“批量初始化”与“启动挂接”两点上。",
    "引文 A：geli(8) 现支持在使用相同口令与／或密钥时一次初始化多个 provider。",
    "A 段是初始化侧：多个 provider 同口令批量初始化，简化了安装期的密钥管理，但把“同一口令保护多卷”的耦合固定下来。",
    "引文 B：geli(8) 的 rc(8) 脚本新增 geli_groups，在 rc.conf 中设置后可挂接多个 provider。",
    "B 段是启动侧：加密卷的挂接被写进 rc 阶段，启动流程必须等解锁完成才能继续；耦合点因此明确落在 rc。",
    "thesis 说“磁盘加密与启动流程耦合，耦合点决定恢复方案”——两段都支持：A 定初始化耦合，B 定启动耦合。",
    "为什么“耦合点”决定恢复？因为恢复方案必须覆盖启动链上的每一个解锁点：漏一个，系统就起不来；多一个，密钥管理就复杂。",
    "geli_groups 的设计还有一层：把多个 provider 归组，等于把“一组卷共用一次解锁”制度化；恢复时要知道组的结构，才能按序挂接。",
    "同口令批初始化的风险也要说：一个口令保护多卷，泄露即全泄；便利与风险在同一个设计里，耦合的强度由用户的选择决定。",
    "对安装器，这两条意味着“全盘加密”的默认路径更顺畅：安装时批量初始化，启动时自动挂接；用户不必手写一长串 geli attach。",
    "对救援，耦合点也是脆弱点：rc 脚本失败、口令错误、provider 缺失，都会让系统停在解锁之前；恢复盘要能复现同一套 geli 命令。",
    "与 12.5.1 的分工：12.5.1 记安装链路三段（UEFI＋GELI＋引导），本节记加密与启动的耦合机制。",
    "与 12.5.3 的呼应：链路完整性的验收（一次安装即可引导加密根卷）正是对本节耦合的检验。",
    "限度：两段都是工具能力条目，不含恢复流程文档；恢复方案的细节须查 geli(8) 手册与 Handbook。",
    "小结：加密与启动的耦合落在两处——初始化（同口令批量 provider）与启动（geli_groups 自动挂接）；耦合点即恢复方案必须覆盖的点。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b063）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）"


def write2(path, sub, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: " + sub.rsplit(".", 1)[0] + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11514", bid14, "CL-RM-%d" % cmin,
              "12.2 errata：EN-19:19.loader（UEFI 加载器内存碎片）。", SRC2),
        block("11515", bid15, "CL-RM-%d" % (cmin + 1),
              "12.3 errata：EN-21:06.microcode（引导期微码加载导致挂起）。", SRC3)]
blk2 = [block("11499", bid0, "CL-RM-%d" % (cmin + 2),
              "12.0 说明记：geli(8) 同口令批量初始化多 provider。", SRC0),
        block("11499", bid0, "CL-RM-%d" % (cmin + 3),
              "12.0 说明记：geli_groups 使 rc 启动时挂接多 provider。", SRC0)]

write2(BASE + r"\12.4-启动加载器进入可编程时代\12.4.3-引导错误的定位法.md",
       "12.4.3", "引导错误的定位法",
       "可编程加载器改变错误定位方式，日志与断点进入引导期。",
       "2026-12-10 g6-b063 以 12.2／12.3 errata（ref 11514／11515，L3）填充；errata 证错误制度化，日志／断点手段另证",
       P1, q1, q2, blk1)
write2(BASE + r"\12.5-UEFI、磁盘加密与安装流程开始形成完整链路\12.5.2-加密与启动的耦合.md",
       "12.5.2", "加密与启动的耦合",
       "磁盘加密与启动流程耦合，耦合点决定恢复方案。",
       "2026-12-10 g6-b063 以 12.0 注记（ref 11499，L3）填充；耦合点＝初始化批处理＋rc 自动挂接",
       P2, q3, q4, blk2)

c.close()
r.close()