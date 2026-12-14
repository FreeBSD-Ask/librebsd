# -*- coding: utf-8 -*-
"""008-6 g6-b068 · V36 12.7.1／12.7.3 T318 填充（12.0／12.3 注记兼容与移除段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b068"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b068-008-6"
now = "2026-12-10 10:00:00"
SRC0 = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC3 = "FreeBSD PROJECT. FreeBSD 12.3-RELEASE release notes[EB/OL].[2026-12-09]."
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

b0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()
b3, t3 = r.execute("select id, block_content from fulltext_blocks where reference_id='11515'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t0, "The ixlv(4) kernel module is now a hard link to iavf(4) for backwards compatibility for upgrading",
         "[r339338] (Sponsored by Panzura)")
q2 = cut(t0, "The legacy gdb(1) utility included in the base system is now installed to /usr/libexec for use with crashinfo(8) .",
         "The gdbserver and gdbtui utilities are no longer installed.")
q3 = cut(t0, "The pmtimer device has been removed from the i386 GENERIC kernel configuration.",
         "Its functionality is now part of apm(4) .")
q4 = cut(t3, "The GENERIC kernel for amd64 now includes options COMPAT_LINUXKPI and the mlx5en(4) device driver.",
         "device driver.")

EVS = [
    (evs[0], b0, "SRC-ref:11499", q1, "12.0 说明记：ixlv(4) 内核模块现为 iavf(4) 的硬链接，以便从更早的 FreeBSD 发行升级时保持向后兼容（r339338，Panzura 赞助）。", 0.9),
    (evs[1], b0, "SRC-ref:11499", q2, "12.0 说明记：基本系统内的旧版 gdb(1) 现安装到 /usr/libexec 供 crashinfo(8) 使用；gdbserver 与 gdbtui 不再安装。", 0.9),
    (evs[2], b0, "SRC-ref:11499", q3, "12.0 说明记：pmtimer 设备已从 i386 GENERIC 内核配置中移除，其功能现属 apm(4)（r327774）。", 0.9),
    (evs[3], b3, "SRC-ref:11515", q4, "12.3 说明记：amd64 的 GENERIC 内核现已包含 options COMPAT_LINUXKPI 与 mlx5en(4) 设备驱动。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.0 说明记 ixlv(4) 作为 iavf(4) 的硬链接保留，理由是向后兼容升级——兼容包袱的计量单位之一是“为升级保留的别名层”。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.0 说明记旧版 gdb 移到 /usr/libexec 仅供 crashinfo 使用、gdbserver 与 gdbtui 不再安装——包袱以“移位＋裁剪”方式减轻，保留最小用途。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.0 说明记 pmtimer 从 i386 GENERIC 移除、功能并入 apm(4)——移除与合并并行，包袱减轻的边界落在“功能是否仍有依赖”。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.3 说明记 amd64 GENERIC 新增 COMPAT_LINUXKPI 与 mlx5en——兼容包袱减轻的同时兼容选项仍在扩展，取舍线取决于目标用户（服务器 vs 升级用户）。", evs[3]),
]
dates = {"SRC-ref:11499": "2018-10-11", "SRC-ref:11515": "2021-12-07"}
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
    "12.7.1 问兼容包袱的计量单位。12.0 说明的两条给出了“别名字段”与“移位裁剪”两种单位。",
    "引文 A：ixlv(4) 内核模块现为 iavf(4) 的硬链接，以便从更早的 FreeBSD 发行升级时保持向后兼容。",
    "A 段是很精确的计量对象：一个硬链接，就是一份“为升级保留的别名”；包袱可以按链接数、按条目数计量。",
    "引文 B：旧版 gdb(1) 现安装到 /usr/libexec 仅供 crashinfo 使用；gdbserver 与 gdbtui 不再安装。",
    "B 段是另一种单位：移位（从 /usr/bin 到 /usr/libexec）＋裁剪（两个附属工具消失）；包袱减轻以“路径与件数”计量。",
    "thesis 说“12.x 使历史兼容包袱明显减轻，减轻程度以移除清单计量”——两段支持“减轻”，但 A 段其实是“保留”，不是移除。",
    "这一点要辨析：兼容包袱的减轻不等于只做减法；别名层与移位保留仍是包袱，只是更小、更可控；计量时应把“保留的兼容层”也计入。",
    "为什么 ix lv 要保留？因为从 11.x 升级的系统中，旧接口调用者可能仍在；硬链接让旧名继续可用，新版名同时生效。",
    "这种做法的成本很低（一个链接），收益是可升级性；性价比高，是包袱管理中的“低代价兼容”。",
    "gdb 的处理成本稍高：路径变了，依赖旧路径的脚本会失效；但只保留 crashinfo 所需的最小功能，包袱被压到最低。",
    "从史学看，“计量单位”的答案不是单一数字，而是一组维度：别名数、移位件数、保留功能面；单看移除条目会低估包袱。",
    "与 12.7.2 的分工：12.7.2 记驱动弃用清单（15 项），本节记兼容层的量与处置方式。",
    "与 12.7.3 的关系：取舍线（ABI 承诺）决定哪些包袱必须留，本节记留的方式。",
    "限度：两段只给单点样本；全卷包袱总量须跨版汇总。",
    "小结：兼容包袱的计量单位＝别名层（硬链接）＋移位裁剪（路径与件数）＋保留功能面；减负不是只做减法，保留的兼容层同样计入。",
]

P2 = [
    "12.7.3 问包袱减轻的取舍线。12.0 的 pmtimer 与 12.3 的 COMPAT_LINUXKPI 恰好构成一对张力。",
    "引文 A：pmtimer 设备已从 i386 GENERIC 内核配置中移除，其功能现属 apm(4)。",
    "引文 B：amd64 的 GENERIC 内核现已包含 options COMPAT_LINUXKPI 与 mlx5en(4) 设备驱动。",
    "A 是减法：旧设备退场、功能并入；B 是加法：兼容层进入默认内核。同一时期，包袱一边减、一边增。",
    "thesis 说“包袱减轻不得破坏 ABI 承诺，边界由兼容测试守定”——A 段支持“可以减”，B 段支持“该留的要留”。",
    "但“ABI 承诺”与“兼容测试”在引文中都没有出现；本节只有移除与新增的事实，没有边界判据的文本。",
    "这须辨析：取舍线可以从行为推断（pmtimer 无用户、linuxkpi 有用户），但推断不是史料；边界的正式表述要到项目政策文档里找。",
    "pmtimer 的移除还有一个技术细节：功能并入 apm，说明“移除”实为“合并”，用户侧行为不变；这是最安全的减负方式。",
    "COMPAT_LINUXKPI 的加入则说明：服务器用户需要 Linux 驱动二进制兼容（如 mlx5en 相关生态），兼容层因此被默认纳入。",
    "两条并读，取舍线的形状出现了：减的是无依赖的旧设备，增的是有用户的兼容层；判据是“依赖与用户”，不是“新旧”。",
    "对发行工程，这种“一边减一边增”的账目最难平衡；GENERIC 的大小与构建时间都随之波动。",
    "与 12.2.3 的呼应：技术债清单是减法的对象池；本节记减法的边界与增法的理由。",
    "与 14.x 的呼应：14.0 的默认内核继续按此逻辑调整（移出窄众、保留兼容）。",
    "限度：两段不含 ABI 承诺文本；本节只记“行为上的取舍”，不替项目下判据。",
    "小结：取舍线的行为形态＝减无依赖旧件（pmtimer→apm）＋增有用户兼容层（COMPAT_LINUXKPI）；判据文本本节无据，只能从行为推断。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b068）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.7-12.x：FreeBSD 的历史兼容包袱开始明显减轻"


def write2(path, sub, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.7\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11499", b0, "CL-RM-%d" % cmin, "12.0 说明记：ixlv 为 iavf 硬链接以保升级兼容。", SRC0),
        block("11499", b0, "CL-RM-%d" % (cmin + 1), "12.0 说明记：旧 gdb 移位至 /usr/libexec，附属工具不再安装。", SRC0)]
blk2 = [block("11499", b0, "CL-RM-%d" % (cmin + 2), "12.0 说明记：pmtimer 移出 i386 GENERIC，功能并入 apm。", SRC0),
        block("11515", b3, "CL-RM-%d" % (cmin + 3), "12.3 说明记：amd64 GENERIC 新增 COMPAT_LINUXKPI 与 mlx5en。", SRC3)]

write2(BASE + r"\12.7.1-兼容包袱的计量单位.md", "12.7.1", "兼容包袱的计量单位",
       "12.x 使历史兼容包袱明显减轻，减轻程度以移除清单计量。",
       "2026-12-10 g6-b068 以 12.0 注记（ref 11499，L3）填充；计量含别名层与移位裁剪，非只移除条目",
       P1, q1, q2, blk1)
write2(BASE + r"\12.7.3-包袱减轻的取舍线.md", "12.7.3", "包袱减轻的取舍线",
       "包袱减轻不得破坏 ABI 承诺，边界由兼容测试守定。",
       "2026-12-10 g6-b068 以 12.0／12.3 注记（ref 11499／11515，L3）填充；取舍行为可证，判据文本无据",
       P2, q3, q4, blk2)

c.close()
r.close()