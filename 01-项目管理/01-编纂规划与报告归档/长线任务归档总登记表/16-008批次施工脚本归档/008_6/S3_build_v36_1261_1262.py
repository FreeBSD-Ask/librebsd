# -*- coding: utf-8 -*-
"""008-6 g6-b067 · V36 12.6.1／12.6.2 T318 填充（12.0／12.1 注记 NUMA 与服务器硬件段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b067"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b067-008-6"
now = "2026-12-10 09:00:00"
SRC0 = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC1 = "FreeBSD PROJECT. FreeBSD 12.1-RELEASE release notes[EB/OL].[2026-12-09]."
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
b1, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='11513'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t0, "The NUMA option has been enabled by default in the amd64 GENERIC and MINIMAL kernel configurations.",
         "[r338602] (Sponsored by Dell EMC Isilon, Netflix)")
q2 = cut(t0, "The bhyve(8) utility has been updated to allow controlling CPU topology from userland.", "[r332298]")
q3 = cut(t0, "Support for powernv POWER9 MMU initialization has been added.", "[r333273]")
q4 = cut(t1, "The mlx5tool(8) utility has been updated to implement firmware update capability for",
         "[r347752] (Sponsored by Mellanox Technologies)")

EVS = [
    (evs[0], b0, "SRC-ref:11499", q1, "12.0 说明记：NUMA 选项已在 amd64 的 GENERIC 与 MINIMAL 内核配置中默认启用（r338602，Dell EMC Isilon 与 Netflix 赞助）。", 0.9),
    (evs[1], b0, "SRC-ref:11499", q2, "12.0 说明记：bhyve(8) 可从用户态控制 CPU 拓扑（r332298）。", 0.9),
    (evs[2], b0, "SRC-ref:11499", q3, "12.0 说明记（硬件支持）：新增 powernv POWER9 MMU 初始化支持（r333273）。", 0.9),
    (evs[3], b1, "SRC-ref:11513", q4, "12.1 说明记：mlx5tool(8) 新增对 ConnectX-4、ConnectX-5、ConnectX-6 的固件更新能力（r347752，Mellanox 赞助）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "12.0 说明记 NUMA 在 amd64 GENERIC 与 MINIMAL 默认启用——NUMA 从可选项变为默认条件，服务器拓扑由此进入默认内核视野。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "12.0 说明记 bhyve 可由用户态控制 CPU 拓扑——拓扑不再是物理机专属，虚拟化环境亦可配置，调度假设的适用范围随之扩大。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.0 说明记新增 powernv POWER9 MMU 初始化支持——服务器级处理器（POWER9）被纳入支持，硬件规格面上移有据。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.1 说明记 mlx5tool 覆盖 ConnectX-4／5／6 的固件更新——200G 级网卡代次接入工具链，互联规格的上移同样可核。", evs[3]),
]
dates = {"SRC-ref:11499": "2018-10-11", "SRC-ref:11513": "2019-11-04"}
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
    "12.6.1 问 NUMA 如何成为普通条件。12.0 说明的两条都指向“默认化”与“可配置化”。",
    "引文 A：NUMA 选项已在 amd64 的 GENERIC 与 MINIMAL 内核配置中默认启用。",
    "A 段是本节 thesis 最直接的证据：默认启用意味着所有 amd64 用户都拿到 NUMA 内核，无论其硬件是否支持；条件从“可选”变为“默认”。",
    "引文 B：bhyve(8) 可从用户态控制 CPU 拓扑。",
    "B 段是拓扑概念的扩展：不只物理机有 NUMA 拓扑，虚拟机也可由用户配置；调度假设的适用范围随之变宽。",
    "thesis 说“NUMA 与多核在 12.x 成为普通服务器条件，调度须感知拓扑”——A 支持“成为普通条件”，B 支持“拓扑可配置”；“调度须感知”属机制推断，本节无直接引文。",
    "这一点要辨析：默认启用 NUMA 只是把特性打开，调度器是否真的按拓扑分配，要看 ULE 与相关提交；发行说明不写调度细节。",
    "默认启用的代价也要说：NUMA 代码路径本身有开销（内存分配、页表位置），对单节点设备是纯负担；项目仍选择默认，说明服务器场景的权重更高。",
    "赞助方（Dell EMC Isilon、Netflix）出现在条目上，佐证动力来自服务器厂商与内容分发方；他们的负载正是多节点大内存。",
    "对用户，默认启用意味着不必重编内核就能获得 NUMA 支持；对嵌入式用户，则意味着默认内核变“重”，可另行裁剪。",
    "从史料看，一句“默认启用”记录了三件事：特性成熟、场景足够普遍、维护方愿意承担默认开销；三者缺一不会默认。",
    "与 14.2.x 的呼应：14.0 把核数上限提至 1024，NUMA 的默认化是其前奏。",
    "与 12.6.2 的分工：本节记特性默认化，12.6.2 记硬件规格面上移。",
    "限度：两条不含调度器实测；“调度须感知拓扑”须以内核代码与性能数据另证。",
    "小结：NUMA 在 12.0 默认启用、bhyve 拓扑可配置——条件普通化与拓扑扩展两侧有据；调度机制本身本节未证。",
]

P2 = [
    "12.6.2 问服务器硬件的规格差异。12.0 与 12.1 各给了一条处理器与互联的样本。",
    "引文 A：新增 powernv POWER9 MMU 初始化支持。",
    "A 段是处理器侧：POWER9 是 IBM 的服务器级芯片，其 MMU 初始化进入支持范围，说明 FreeBSD 的服务器平台清单在上移。",
    "引文 B：mlx5tool 新增对 ConnectX-4、ConnectX-5、ConnectX-6 的固件更新能力。",
    "B 段是互联侧：ConnectX-6 对应 200G 级以太网，工具链跟进到最新代次，说明高速网络不再是“外挂”，而是基本系统工具的一部分。",
    "thesis 说“服务器硬件规格面上移，系统须适配更大内存与更多核心”——两段支持“规格面上移”（处理器与网卡），但“更大内存与更多核心”的适配细节本节无直接引文。",
    "这一点须辨析：POWER9 与 ConnectX-6 证明支持面扩展，不证明内存与核数的具体适配；后者要靠 14.2.x 的 1024 核段与内核参数。",
    "两条的赞助方也提示资源来源：IBM 平台的移植多由厂商或社区专项投入，Mellanox 则直接赞助工具开发；硬件支持与厂商投入高度耦合。",
    "对用户，规格上移的好处是“新硬件能跑”：POWER9 服务器与 200G 网卡可原生使用；代价是旧硬件的相对地位下降。",
    "对发行工程，新增平台与网卡代次都进入测试矩阵；矩阵扩展的速度受人力约束，这也是为何 12.x 期的支持面扩张有选择。",
    "从比较看，同期 Linux 对 POWER9 的支持更早更广；FreeBSD 的跟进说明其服务器定位仍在，但资源有限。",
    "与 12.6.1 的分工：12.6.1 记 NUMA 默认化（软件条件），本节记新硬件支持（硬件条件）。",
    "与 12.6.3 的关系：拓扑感知的调度开销是软件后果，12.6.3 另有其题。",
    "限度：两段只覆盖处理器与网卡两类；存储与其他外设的规格上移未在引文中。",
    "小结：服务器规格面上移有两条硬证据——POWER9 MMU 支持与 ConnectX-4/5/6 固件工具；内存与核数的具体适配须引 14.2.x。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b067）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.6-NUMA、多核与现代服务器硬件成为普通系统条件"


def write2(path, sub, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.6\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11499", b0, "CL-RM-%d" % cmin, "12.0 说明记：NUMA 在 amd64 GENERIC／MINIMAL 默认启用。", SRC0),
        block("11499", b0, "CL-RM-%d" % (cmin + 1), "12.0 说明记：bhyve 可从用户态控制 CPU 拓扑。", SRC0)]
blk2 = [block("11499", b0, "CL-RM-%d" % (cmin + 2), "12.0 说明记：powernv POWER9 MMU 初始化支持。", SRC0),
        block("11513", b1, "CL-RM-%d" % (cmin + 3), "12.1 说明记：mlx5tool 覆盖 ConnectX-4／5／6 固件更新。", SRC1)]

write2(BASE + r"\12.6.1-NUMA 成为普通条件.md", "12.6.1", "NUMA 成为普通条件",
       "NUMA 与多核在 12.x 成为普通服务器条件，调度须感知拓扑。",
       "2026-12-10 g6-b067 以 12.0 注记（ref 11499，L3）填充；默认化与拓扑可配置有据，调度机制另证",
       P1, q1, q2, blk1)
write2(BASE + r"\12.6.2-服务器硬件的规格差异.md", "12.6.2", "服务器硬件的规格差异",
       "服务器硬件规格面上移，系统须适配更大内存与更多核心。",
       "2026-12-10 g6-b067 以 12.0／12.1 注记（ref 11499／11513，L3）填充；规格上移有据，内存与核数适配另证",
       P2, q3, q4, blk2)

c.close()
r.close()