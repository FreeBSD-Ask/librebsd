# -*- coding: utf-8 -*-
"""008-6 g6-b062 · V36 12.3.2／12.4.2 T318 填充（12.1 CPUTYPE 段、12.0 freebsd-update 段、12.3 loader 段、12.2 console 段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b062"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b062-008-6"
now = "2026-12-10 04:00:00"
SRC1 = "FreeBSD PROJECT. FreeBSD 12.1-RELEASE release notes[EB/OL].[2026-12-09]."
SRC0 = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC3 = "FreeBSD PROJECT. FreeBSD 12.3-RELEASE release notes[EB/OL].[2026-12-09]."
SRC2 = "FreeBSD PROJECT. FreeBSD 12.2-RELEASE release notes[EB/OL].[2026-12-09]."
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

bid13, t13 = r.execute("select id, block_content from fulltext_blocks where reference_id='11513'").fetchone()
bid0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()
bid15, t15 = r.execute("select id, block_content from fulltext_blocks where reference_id='11515'").fetchone()
bid14, t14 = r.execute("select id, block_content from fulltext_blocks where reference_id='11514'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t13, "Starting with FreeBSD-13.0, the default CPUTYPE for the i386 architecture will change from 486 to 686 .",
         "This change does not affect the FreeBSD 12.x series of releases.")
q2 = cut(t0, "Binary upgrades between RELEASE versions (and snapshots of the various security branches) are supported using the freebsd-update(8) utility.",
         "The freebsd-update(8) utility requires that the host being upgraded have Internet connectivity.")
q3 = cut(t15, "The boot loader will now support booting an OS from a memory disk.",
         "A new OID, hint.dev.X.disabled was added to lua loader prevent device attachment during boot.")
q4 = cut(t14, "The console is now displayed within the boot loader, allowing to toggle between available console devices.",
         "[r366691]")

EVS = [
    (evs[0], bid13, "SRC-ref:11513", q1, "12.1 说明记（未来发行）：自 13.0 起 i386 默认 CPUTYPE 由 486 改为 686，正式发布件将要求 686 级 CPU；13.0 仍支持旧 CPU 但需自行构建；该变更不影响 12.x 系列。", 0.9),
    (evs[1], bid0, "SRC-ref:11499", q2, "12.0 说明记：RELEASE 版本之间（及各安全分支快照）的二进制升级由 freebsd-update(8) 支持，可更新未改动的用户态工具与 GENERIC 内核；该工具要求被升级主机具备 Internet 连接。", 0.9),
    (evs[2], bid15, "SRC-ref:11515", q3, "12.3 说明记：引导器现支持从内存盘引导操作系统，支持无特性池，并接受 zfs 特性 com.delphix:bookmark_written 与 com.datto:bookmark_v2；新增 OID hint.dev.X.disabled 以在引导期阻止设备挂接。", 0.9),
    (evs[3], bid14, "SRC-ref:11514", q4, "12.2 说明记：控制台现显示在引导器内，可在可用控制台设备之间切换（r366691）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.1 说明记 i386 默认 CPUTYPE 自 13.0 起由 486 改 686，并明言不影响 12.x 系列——收紧以版次为界，在服分支不被波及，这是退出不扰动主体的文本证据。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.0 说明记 freebsd-update(8) 支持跨 RELEASE 与安全分支的二进制升级——升级路径是连续性的一环，用户不必重装即可留在主线。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.3 说明记引导器支持内存盘引导、无特性池与新增 zfs 特性、hint.dev.X.disabled 控设备挂接——引导能力按环境需求扩展，脚本化引导的收益落在环境适配上。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.2 说明记控制台显示在引导器内、可切换控制台设备——多控制台场景的自助切换是安装与救援期的直接收益。", evs[3]),
]
if not SKIP_DB:
    for idx, (ev, bid, src, q, fact, conf) in enumerate(EVS):
        c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
          evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
          values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
                   {"SRC-ref:11513": "2019-11-04", "SRC-ref:11499": "2018-10-11",
                    "SRC-ref:11515": "2021-12-07", "SRC-ref:11514": "2020-10-20"}[src], "day", conf, now, now])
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
    "12.3.2 问退出如何与连续性平衡。12.1 与 12.0 的两段分别给了“收紧有界”与“升级有路”两条证据。",
    "引文 A：自 13.0 起 i386 默认 CPUTYPE 由 486 改为 686，正式发布件将要求 686 级 CPU；13.0 仍支持旧 CPU 但需自行构建；该变更不影响 12.x 系列。",
    "A 段是“收紧以版次为界”的典型：变更预告在先、生效在 13.0、声明不触及 12.x；在服分支因此不被扰动。",
    "引文 B：RELEASE 版本之间及各安全分支快照的二进制升级由 freebsd-update(8) 支持，可更新未改动的用户态工具与 GENERIC 内核，要求主机具备 Internet 连接。",
    "B 段是“升级有路”：用户不必重装即可跟随主线；连续性因此不是抽象承诺，而是一条可执行的升级路径。",
    "thesis 说“退出须保证主体系统连续，平衡由 ABI 与包仓库维持”——两段支持“连续”与“有界”，但 ABI 承诺与包仓库的作用在本节引文中只是间接体现。",
    "这一点必须辨析：CPUTYPE 段落讲的是构建与发布件的 CPU 级别，不是 ABI；freebsd-update 段落讲的是升级通道，不是包仓库。",
    "若严格按 thesis 的措辞，本节的证据只覆盖一半：连续性靠“变更限定在版次边界内”＋“升级路径畅通”；ABI 与包仓库的具体机制须由 12.4／12.5 与 12.7 各节补。",
    "为什么“不影响 12.x 系列”这句话重要？因为它把变更的适用范围写成了可核的承诺；用户据此可以决定是否升级。",
    "13.0 仍支持旧 CPU 但需自行构建——这句是缓冲条款：官方发布件不再覆盖，但源码路径仍在；退出因此不是断供。",
    "freebsd-update 的 Internet 要求也值得记：升级路径不是无条件的，离线环境须另想办法；连续性的边界条件写在工具说明里。",
    "从史料学看，这两段的组合很有代表性：一段是前瞻声明（发布会改变什么），一段是操作规程（怎么跟上）；连续性正是两者的交点。",
    "与 12.3.1 的分工：12.3.1 记退出按版次推进，本节记退出如何不波及主体。",
    "与 12.3.3 的呼应：公告与缓冲的机制，本节从“版次范围”与“升级路径”两个角度再证一次。",
    "限度：两段都不含 ABI 测试与包仓库数据；thesis 的后半须另证，本节不作过度归因。",
    "小结：退出与连续性的平衡＝变更限定在版次边界内（不影响 12.x）＋升级路径畅通（freebsd-update）；ABI 与包仓库的作用本节仅间接可见。",
]

P2 = [
    "12.4.2 问脚本化引导的收益落在哪里。12.3 与 12.2 的注记给了两个场景：内存盘与多控制台。",
    "引文 A：引导器现支持从内存盘引导操作系统、支持无特性池、接受两个新的 zfs 特性；新增 OID hint.dev.X.disabled，在引导期阻止设备挂接。",
    "A 段是环境适配的收益：内存盘引导对应无盘与虚拟化场景，无特性池对应精简存储，hint.dev.X.disabled 对应“某设备在引导期不挂接”的特殊需求。",
    "引文 B：控制台现显示在引导器内，可在可用控制台设备之间切换。",
    "B 段是安装与救援场景的收益：多控制台（串口＋显卡）并存时，用户不必预先猜设备，引导期即可切换。",
    "thesis 说“脚本化引导便于多环境适配，收益体现在安装与救援场景”——两段都支持，且把“多环境”具体化为内存盘、无特性池与多控制台三类。",
    "但要注意：这两条不是“脚本”本身，而是引导器能力；脚本化的收益是通过这些能力实现的，不能把能力条目直接当脚本证据。",
    "hint.dev.X.disabled 的手法尤其“脚本味”：用 OID 配置在引导期做条件性决策，等价于一行配置的 if 语句；这是可编程引导的具体形态。",
    "内存盘引导的收益还与镜像工程相关：同一套引导器可在物理机与虚拟机间复用，安装介质构造更灵活。",
    "多控制台切换的收益则直接可见：服务器无显卡、只有串口时，引导器能自动或手动切到串口，救援因此不必拆机。",
    "从时序看，12.2 给控制台切换、12.3 给内存盘与新特性，收益是逐版累积的；脚本化不是一次交付，而是持续扩展能力面。",
    "与 12.4.1 的分工：12.4.1 记解释器更换与配置项（能力本身），本节记这些能力带来的场景收益。",
    "与 12.4.3 的分工：本节记收益，12.4.3 记代价（错误定位变难）。",
    "限度：两段都是能力条目，不含用户实测数据；收益的大小须以运维记录佐证，本节只记能力与场景的对应。",
    "小结：脚本化引导的收益＝环境适配（内存盘、无特性池、设备挂接控制）＋安装救援便利（多控制台切换）；收益逐版累积，能力条目是收益的证据形态。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b062）\n\n"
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


blk1 = [block("11513", bid13, "CL-RM-%d" % cmin,
              "12.1 说明记：i386 默认 CPUTYPE 自 13.0 起 486→686；不影响 12.x 系列。", SRC1),
        block("11499", bid0, "CL-RM-%d" % (cmin + 1),
              "12.0 说明记：freebsd-update(8) 支持跨 RELEASE 与安全分支二进制升级。", SRC0)]
blk2 = [block("11515", bid15, "CL-RM-%d" % (cmin + 2),
              "12.3 说明记：内存盘引导、无特性池、新 zfs 特性、hint.dev.X.disabled。", SRC3),
        block("11514", bid14, "CL-RM-%d" % (cmin + 3),
              "12.2 说明记：控制台显示在引导器内、可切换设备。", SRC2)]

write2(BASE + r"\12.3-历史架构的连续退出（2018–2021）\12.3.2-退出与连续性的平衡.md",
       "12.3.2", "退出与连续性的平衡",
       "退出须保证主体系统连续，平衡由 ABI 与包仓库维持。",
       "2026-12-10 g6-b062 以 12.1／12.0 注记（ref 11513／11499，L3）填充；文本只证“版次有界＋升级有路”，ABI／包仓库仅间接可见",
       P1, q1, q2, blk1)
write2(BASE + r"\12.4-启动加载器进入可编程时代\12.4.2-脚本化引导的收益.md",
       "12.4.2", "脚本化引导的收益",
       "脚本化引导便于多环境适配，收益体现在安装与救援场景。",
       "2026-12-10 g6-b062 以 12.3／12.2 注记（ref 11515／11514，L3）填充；能力条目为收益的证据形态",
       P2, q3, q4, blk2)

c.close()
r.close()