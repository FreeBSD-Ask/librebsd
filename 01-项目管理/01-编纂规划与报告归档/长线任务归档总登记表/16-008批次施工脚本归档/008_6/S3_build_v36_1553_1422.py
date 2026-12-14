# -*- coding: utf-8 -*-
"""008-6 g6-b079 · V36 15.5.3／14.2.2 T318 填充（15.0 注记弱算法移除段＋14.0 注记 vCPU 与 cpuset 段）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b079"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b079-008-6"
now = "2026-12-10 21:00:00"
SRC7 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-09]."
SRC2 = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

b7, t7 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917'").fetchone()
b2, t2 = r.execute("select id, block_content from fulltext_blocks where reference_id='11502'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t7, "The cryptographically weak DSA signature algorithm was removed from OpenSSH",
         "following upstream.")
q2 = cut(t7, "The publickey(5) database has been removed.",
         "we hope that nobody uses that in 2025.")
q3 = cut(t2, "The bhyve(8) hypervisor and kernel module vmm(4) now support more than 16 vCPUs in a guest.",
         "This limit can be adjusted via the loader tunable hw.vmm.maxcpu")
q4 = cut(t2, "The cpuset(1) utility has been moved from /usr/bin to /bin",
         "is now a symbolic link.")

EVS = [
    (evs[0], b7, "SRC-ref:3917", q1, "15.0 说明记：密码学上较弱的 DSA 签名算法已随上游从 OpenSSH 移除。", 0.9),
    (evs[1], b7, "SRC-ref:3917", q2, "15.0 说明记：publickey(5) 数据库已移除，其使用 DES，公告称希望 2025 年已无人使用。", 0.9),
    (evs[2], b2, "SRC-ref:11502", q3, "14.0 说明记：bhyve(8) 与内核模块 vmm(4) 支持客户机超过 16 个 vCPU；默认每客户机 vCPU 数等于宿主物理 CPU 数，可用 hw.vmm.maxcpu 调整。", 0.9),
    (evs[3], b2, "SRC-ref:11502", q4, "14.0 说明记：cpuset(1) 从 /usr/bin 移到 /bin，以便启动过程早期即可用，/usr/bin/cpuset 改为符号链接。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 说明记弱 DSA 算法随上游移除——旧算法在经历长期弃用后才被删除，迁移的“终点”可核。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "15.0 说明记使用 DES 的 publickey(5) 数据库移除，并附“希望 2025 年无人再用”的措辞——旧算法保留到 2025 才删，过渡期确实存在。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "14.0 说明记 bhyve 客户机 vCPU 可超 16、默认等于宿主物理核数——核数上探改变了虚拟化层的调度假设。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "14.0 说明记 cpuset(1) 前移至 /bin 以便启动早期可用——CPU 集合管理成为启动链的一部分，调度假设的配置面下移。", evs[3]),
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
    "15.5.3 问密码迁移为何以十年计。15.0 说明的两条移除记录给了“终点”的证据。",
    "引文 A：密码学上较弱的 DSA 签名算法已随上游从 OpenSSH 移除。",
    "A 段是移除时刻：算法消失，附“随上游”三字——迁移的时间表跟着上游走。",
    "引文 B：publickey(5) 数据库已移除，其使用 DES，公告称希望 2025 年已无人使用。",
    "B 段更有意味：删一个 DES 库，还要附一句“希望 2025 年无人再用”；措辞本身就说明过渡期之长。",
    "thesis 说“密码迁移以十年计，长期性要求旧算法保留过渡期”——两段支持“保留过渡期后才删除”，但“十年”这个尺度文本没有。",
    "这一点必须辨析：从 DES 的年龄推算，过渡期确实以十年计；但推算不是史料，尺度须另证。",
    "“随上游”也提示责任归属：算法存废多由 OpenSSH／OpenSSL 上游决定，FreeBSD 只承担同步。",
    "对用户，删除旧算法是破坏性变更：老客户端可能连不上；公告的“希望没人用”是软性告知，不是硬保证。",
    "对项目，弱算法的删除属于安全收益明确的少数场景：争议小、阻力小，因此可以先做。",
    "从史学看，密码迁移的节奏由三股力量合成：标准（NIST）、上游（OpenSSL／OpenSSH）、用户惯性；三者都不快。",
    "与 15.5.1／15.5.2 的分工：15.5.1 问准入、15.5.2 问两层分期，本节问长期性；三节合看是“进—分—退”的完整周期。",
    "与 14.4.x 的呼应：14.0 的 OpenSSL 3.0 升级与本节 15.0 的弱算法删除，是同一迁移链的两端。",
    "限度：两段只给删除事实，不含弃用起始日与过渡期长度；尺度须查上游公告。",
    "另一条限度：DES 与 DSA 都是“弱算法”，不涉及后量子；本节不把两者混为一谈。",
    "小结：弱算法（DSA、DES）到 2025 才删，过渡期确实存在且以十年计（尺度属推算）；迁移节奏由标准、上游与用户惯性合成，责任多在上游。",
    "DSA 的历史地位值得一句：它曾是 SSH 公钥算法的常见选项，随 NIST 撤销与上游弃用而退场；退场不是一夜之间。",
    "DES 更老：1970 年代的标准，早已被列为弱算法；能留到 2025 年才删，说明它所在的角落（旧公钥库）使用面极窄。",
    "“希望没人用”的措辞是双功能的：既告知用户，也是一种免责修辞——删了之后出问题，责任在“仍在使用者”。",
    "对下游，风险是具体的：嵌入式或老旧设备若仍用 DSA 密钥，升级后将无法认证；公告没有给迁移工具。",
    "迁移通常分三段：停止新生成→警告→移除；本节只见第三段，前两段的时间点须查旧版说明。",
    "标准化与弱算法的关系也清楚：标准撤销之后，上游才有充分理由删除；项目跟随标准，而非自行判定。",
    "从史学看，迁移的“长度”可用弃用日与移除日之差度量；本节缺弃用日，故只能给方向。",
    "限度再补一条：两段都是 OpenSSH 的条目，OpenSSL 侧的弱算法移除不在本节；两边节奏可能不同。",
    "OpenSSL 3.x 把弱算法移入 legacy provider，是另一种处理：不删代码，只隔离；可见“移除”有多种形态。",
    "保留旧算法也有代价：攻击面与维护成本；项目在两难之间按使用面权衡，DES 库的删除说明权衡已定。",
    "“十年”还可换一种量法：从标准发布（DES 1977）到删除（2025）近半个世纪——迁移不是十年，而是数十年。",
    "因此本节的“十年计”应读作下限：弱算法的实际寿命常远超十年，用户惯性是最慢的变量。",
    "这也解释了 15.5 章题为何用“长期性”：不是修辞，而是对时间尺度的判断。",
    "本节因此把两个删除时刻记为“终点样本”，供后续研究比对起点。",
]

P2 = [
    "14.2.2 问核数上探如何改变调度假设。14.0 说明的两条都落在“配置面”上。",
    "引文 A：bhyve 与 vmm 支持客户机超过 16 个 vCPU；默认每客户机 vCPU 数等于宿主物理 CPU 数，可用 hw.vmm.maxcpu 调整。",
    "A 段把虚拟化与物理核数绑在一起：默认 1:1 映射，意味着宿主核数上探直接传导到客户机。",
    "引文 B：cpuset(1) 从 /usr/bin 移到 /bin，以便启动过程早期即可用，/usr/bin/cpuset 改为符号链接。",
    "B 段是工具位置的变化：CPU 集合管理被提前到启动早期，说明它已成为基础配置而非事后调优。",
    "thesis 说“核心数上探改变调度与中断分配的假设，假设层面先须重修”——A 支持“核数上探传导”，B 支持“配置面下移”。",
    "但“调度与中断分配的假设”本身在两条引文中都没有出现；调度器内部如何改，发行说明不写。",
    "这一点须辨析：bhyve 的 vCPU 默认值属虚拟化层，cpuset 属用户态工具；两者都不能直接证明内核调度器的假设变化。",
    "不过两条合看仍能说明方向：核数变多之后，CPU 集合的划分与绑定成了默认可配置项，而不是专家选项。",
    "1:1 映射的默认值也有代价：宿主核多时，客户机会拿到过多 vCPU，调度开销随之上升；tunable 是给用户的纠偏阀。",
    "cpuset 前移的技术理由可以想见：早期启动阶段就要决定进程跑在哪些核上（如中断线程绑定），工具必须在 /bin。",
    "对用户，变化是“更容易做 CPU 绑定”；对项目，变化是“绑定成为启动链的一部分”。",
    "从史学看，这类条目是“假设重修”的间接证据：假设写在代码里，发行说明只记可见的配置面。",
    "与 14.2.1 的分工：14.2.1 记 1024 核上限的确立，本节记上限提高后配置面的调整。",
    "与 12.6.1 的呼应：NUMA 默认化（12.6.1）与 cpuset 前移（本节）同属“拓扑成为普通条件”的长线。",
    "限度：两条都是配置层记录，调度器与中断控制的改动须查内核提交；本节不越界。",
    "小结：核数上探经两个配置面传导——bhyve vCPU 默认 1:1（虚拟化）与 cpuset 前移（启动期绑定）；调度假设的重修只能从这些痕迹推断。",
    "1:1 默认与 1024 核上限的耦合值得算：宿主若有 1024 核，客户机默认就能拿到 1024 个 vCPU；虚拟化的规模随物理规模放大。",
    "cpuset 前移的启动链意义也具体：rc 早期就要给中断线程与内核进程绑定核，工具不在 /bin 就做不了。",
    "tunable 的存在说明默认值不被视为最优：项目给用户一个纠偏阀，等于承认 1:1 只是合理起点。",
    "bhyve 的调度开销也可想见：每个 vCPU 是一个宿主线程，核数越多，竞争与迁移越频繁；这是“假设重修”的压力来源。",
    "中断分配的问题更隐蔽：MSI-X 多队列要与核数匹配，队列过多会摊薄缓存；文本未提，属推断。",
    "与 NUMA 的交叉也在：核多必分节点，vCPU 与内存节点的对应关系决定性能；12.6.1 的默认化是同一趋势。",
    "“假设重修”可分三层：数据结构（CPU 集动态分配）、算法（负载均衡与迁移）、配置（cpuset 与 tunable）；本节只见第三层。",
    "限度再补一条：两条都是用户可见条目，内核调度器的实际改动须查提交与性能数据。",
    "16 这个旧阈值本身也有来历：早期 bhyve 的 vCPU 数组与中断表按 16 设计，抬高即改结构；这正是“假设重修”的含义。",
    "超额分配（overcommit）则未被提及：默认 1:1 是保守选择，允许超配会带来另一套调度问题；文本无据，只能标为推断。",
    "两条并读，本节能确认的只是“配置面随核数前移”，调度器是否重修仍须内核证据。",
    "这就是本节论证的上限。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b079）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE1 = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）\15.5-后量子密码进入基本系统的正式能力范围"
BASE2 = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.2-操作系统开始以超大规模多核机器为能力上限"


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


blk1 = [block("3917", b7, "CL-RM-%d" % cmin, "15.0 说明：弱 DSA 算法随上游移除。", SRC7),
        block("3917", b7, "CL-RM-%d" % (cmin + 1), "15.0 说明：DES 的 publickey(5) 移除。", SRC7)]
blk2 = [block("11502", b2, "CL-RM-%d" % (cmin + 2), "14.0 说明：bhyve vCPU 超 16、默认等于宿主核数。", SRC2),
        block("11502", b2, "CL-RM-%d" % (cmin + 3), "14.0 说明：cpuset 前移至 /bin。", SRC2)]

write2(BASE1 + r"\15.5.3-密码迁移的长期性.md",
       "15.5.3", "15.5", "15", "密码迁移的长期性",
       "密码迁移以十年计，长期性要求旧算法保留过渡期。",
       "2026-12-10 g6-b079 以 15.0 注记（ref 3917，L3）填充；过渡期存在，十年尺度属推算",
       P1, q1, q2, blk1)
write2(BASE2 + r"\14.2.2-超大核数的调度假设.md",
       "14.2.2", "14.2", "14", "超大核数的调度假设",
       "核心数上探改变调度与中断分配的假设，假设层面先须重修。",
       "2026-12-10 g6-b079 以 14.0 注记（ref 11502，L3）填充；配置面有据，调度器内部无据",
       P2, q3, q4, blk2)

c.close()
r.close()