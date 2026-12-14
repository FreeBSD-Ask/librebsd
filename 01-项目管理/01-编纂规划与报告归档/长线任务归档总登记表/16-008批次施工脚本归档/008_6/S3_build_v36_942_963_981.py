# -*- coding: utf-8 -*-
"""008-6 g6-b088 · V36 第 9 章 9.4.2／9.6.3／9.8.1 T318 填充。

⚠ 写库后三篇正文经少量扩写（补 CJK 至 1 200 以上，FR-031），以工作树 .md 为准；
   本脚本仅复核数据库写入（evidence／claim／claim_evidence／raw_source）与引文切取。

源：FreeBSD 9.2-RELEASE 注记（ref 11552，ZFS TRIM／lz4）、
     FreeBSD 9.0-RELEASE 详细注记（ref 11550，Capsicum／bsdinstall）、
     FreeBSD 9.3-RELEASE 注记（ref 11543，release.sh 用 pkg 填充 DVD）。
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
TAG = "008-6-g6-b088"
SESSION = "DESKTOP-M5P610N:main-b088"
BATCH = "supp-V36-b088-008-6"
now = "2026-12-11 21:50:00"
SRC1 = "FreeBSD PROJECT. FreeBSD 9.2-RELEASE release notes[EB/OL].[2013-09-30]."
SRC2 = "FreeBSD PROJECT. FreeBSD 9.0-RELEASE detailed release notes[EB/OL].[2012-01-12]."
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
                        "--tag", TAG, "--session", SESSION, "--count", "6"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 5, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 7)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(6):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

# ── raw_source 登记（三份新入库发行注记；幂等：已存在则跳过） ──
SRC_META = {
    "SRC-ref:11552": ("11552", "2013", "https://www.freebsd.org/releases/9.2R/relnotes/",
                      "2013_FreeBSD_9.2R_release_notes.html"),
    "SRC-ref:11550": ("11550", "2012", "https://www.freebsd.org/releases/9.0R/relnotes-detailed/",
                      "2011_FreeBSD_9.0R_relnotes_detailed.html"),
    "SRC-ref:11543": ("11543", "2014", "https://www.freebsd.org/releases/9.3R/relnotes/",
                      "2014_FreeBSD_9.3R_release_notes.html"),
}
import hashlib

if not SKIP_DB:
    for sid, (pk, yr, url, fn) in SRC_META.items():
        if c.execute("select count(*) from raw_source where source_id=?", [sid]).fetchone()[0]:
            print("raw_source 已存在", sid)
            continue
        fp = ROOT + r"\04-现代研究文献\03-文献下载\06-html-snapshots\\" + fn
        fh = hashlib.sha256(open(fp, "rb").read()).hexdigest()
        ft_txt = r.execute("select content from fulltext where reference_id=?", [pk]).fetchone()[0]
        th = hashlib.sha256(ft_txt.encode()).hexdigest()
        title = r.execute("select title from reference where id=?", [pk]).fetchone()[0]
        c.execute("""insert into raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,
          title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,
          first_hand,contemporary,retrospective,provenance_url,acquired_at,acquisition_method,
          legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision,
          date_start,date_end,date_certainty,date_display)
          values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                  [sid, "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
                   "references", pk, fh, title, "academic_work", "book", 2,
                   "source_tier=primary;status=active", yr, "year", "FreeBSD Project",
                   False, False, False, url, "2026-12-11", "web_fetch_official",
                   "active", now, now, "db_fulltext",
                   "04-现代研究文献/03-文献下载/06-html-snapshots/" + fn, "content", th, 1,
                   yr + "-01-01", yr + "-12-31", "unknown", yr])
        print("raw_source 写入", sid)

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


# ── 9.4.2 故障切换的存储前提（ref 11552） ──
q1 = cut(t52, "The ZFS filesystem now supports TRIM when used on solid state drives.",
         "vfs.zfs.trim.txg_delay : Delay TRIMs by up to this many TXGs")
q2 = cut(t52, "The ZFS filesystem now supports lz4 compression.", "[ r247309 ]")

# ── 9.6.3 安全模型的扩展代价（ref 11550） ──
q3 = cut(t50, "The FreeBSD kernel now supports Capsicum Capability Mode.",
         "using a capability model in which the capabilities are file descriptors.")
q4 = cut(t50, "Two new kernel options CAPABILITIES and CAPABILITY_MODE have been added to the GENERIC kernel.",
         "to the GENERIC kernel.")

# ── 9.8.1 安装流程的定义权（ref 11550／11543） ──
q5 = cut(t50, "A new installer bsdinstall (8) has been added and integrated into installation ISO images.",
         "utility is also available for configuration after the installation.")
q6 = cut(t43, "The release.sh script and release Makefile have been updated to use pkg(7) to populate the dvd installation medium.",
         "to populate the dvd installation medium.")

EVS = [
    (evs[0], b52, "SRC-ref:11552", q1,
     "9.2 注记记：ZFS 在固态盘上支持 TRIM 且默认启用，并给出 trim.enabled／max_interval／timeout／txg_delay 四个可调参数。", 0.9),
    (evs[1], b52, "SRC-ref:11552", q2, "9.2 注记记：ZFS 支持 lz4 压缩。", 0.9),
    (evs[2], b50, "SRC-ref:11550", q3,
     "9.0 详细注记记：内核支持 Capsicum 能力模式，能力即文件描述符。", 0.9),
    (evs[3], b50, "SRC-ref:11550", q4,
     "9.0 详细注记记：CAPABILITIES 与 CAPABILITY_MODE 两个内核选项加入 GENERIC。", 0.9),
    (evs[4], b50, "SRC-ref:11550", q5,
     "9.0 详细注记记：新增 bsdinstall 并集成进安装 ISO 镜像，sysinstall 仍可用于安装后配置。", 0.9),
    (evs[5], b43, "SRC-ref:11543", q6,
     "9.3 注记记：release.sh 与 release Makefile 改用 pkg(7) 填充 DVD 安装介质。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin,
     "9.2 注记记 ZFS 在固态盘上支持 TRIM 且默认启用，四个 tunable 说明通知以队列延迟批量执行——释放块即时告知设备，是切换后写入可用的存储侧前提。", evs[0]),
    ("CL-RM-%d" % (cmin + 1),
     "9.2 注记记 ZFS 支持 lz4 压缩——以低 CPU 开销换数据体积下降，恢复时的读写量随之缩小，属机制推断而非文本直述。", evs[1]),
    ("CL-RM-%d" % (cmin + 2),
     "9.0 详细注记记内核支持 Capsicum 能力模式，能力即文件描述符——权限单位由用户身份转为已打开对象，最小权限落到接口层。", evs[2]),
    ("CL-RM-%d" % (cmin + 3),
     "9.0 详细注记记 CAPABILITIES 与 CAPABILITY_MODE 两选项加入 GENERIC——机制随默认内核可得，同时保留裁剪可能。", evs[3]),
    ("CL-RM-%d" % (cmin + 4),
     "9.0 详细注记记新增 bsdinstall 并集成进安装 ISO，sysinstall 保留用于安装后配置——换代以并存过渡而非一刀切换完成。", evs[4]),
    ("CL-RM-%d" % (cmin + 5),
     "9.3 注记记 release.sh 与 release Makefile 改用 pkg(7) 填充 DVD 介质——安装流程的定义权收归发行工程脚本，流程本身成为发行件的一部分。", evs[5]),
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

P942 = [
    "9.4.2 问故障切换的存储前提由什么构成。9.x 的两份官方文本给出存储侧的两项变化。",
    "引文 A：ZFS 在固态盘上支持 TRIM，且默认启用；发行说明同时列出四个可调参数——开关、队列最大间隔、延迟秒数与以 TXG 计的延迟。",
    "A 段是释放侧的机制：TRIM 把“已释放的块”即时告知底层设备，固态盘的垃圾回收因此不必等到写入时才发现空洞。",
    "默认启用意味着新装系统即刻受益，不需要用户手工打开；四个参数则说明通知以队列化、延迟批量的方式执行——延迟换批量，批量换吞吐。",
    "引文 B：ZFS 支持 lz4 压缩。",
    "B 段是容量侧的机制：lz4 以较低的 CPU 开销换取压缩比，同样物理容量容纳更多数据；数据体积下降，恢复时的读写量随之缩小。",
    "thesis 说“ZFS 的压缩与 TRIM 支持改善切换后的恢复速度”——两份发行说明只说明“TRIM 默认开、lz4 可用”，没有一句谈故障切换或恢复时间。",
    "从机制上可推出两条合理路径：其一，TRIM 使固态盘保持可写块储备，切换后写入不至于先触发大规模垃圾回收；其二，压缩降低数据体积，恢复时搬运量下降。",
    "但这是编纂的机制推断，不是史料断言，必须标明：发行说明是变更清单，不是性能评测，恢复速度的量化须另找基准或运维报告。",
    "另一条辨析：TRIM 的收益依赖介质与文件系统支持，非固态盘上无意义；“默认启用”改变的是默认值，不等于在所有部署里都必然生效。",
    "还有一条时间线要分清：UFS 在 9.0 已支持 TRIM（newfs／tunefs 的 -t 标志），ZFS 到 9.2 才默认启用——两条线不同，勿混为一谈。",
    "与 9.4.1 的分工：9.4.1 记连续运行的资源约束，从故障域划定停机边界；本节只记存储侧的两项能力，切换编排（心跳、仲裁、浮动地址）不在本节。",
    "与 9.4.3 的呼应：9.4.3 记维护窗口的压缩手法（ZFS 书签纳入增量备份），本节记切换窗口的存储前提，两者都以“窗口可缩短”为共同指向。",
    "限度：lz4 只说“支持”，未说是否默认启用压缩；压缩算法参数与校验方式亦未列出，须查 zfs(8) 属性默认值。",
    "另一条限度：TRIM 的四个 tunable 只给出名字与单位，未给默认值；延迟窗口多大、队列多深，文本不载。",
    "小结：故障切换的存储前提在 9.x 由两项能力支撑——TRIM（默认启用、队列可调）与 lz4 压缩（可用）；“改善恢复速度”是机制推断，量化待另证。",
    "把这两项放在 9.x 的语境里看，它们都是“平台成熟”的迹象：存储不再只是容量与可靠性，还包含介质特性的利用与数据体积的管理。",
    "再补一层：TRIM 与压缩对故障切换的意义不在“更快”，而在“更可预期”。切换时刻最怕的是存储子系统进入不可控的长尾——回收队列堆积、写入放大飙升；提前把释放块告知设备、把数据体积压下去，等于把长尾削平。",
    "对高可用环境而言，前提不是某个功能开关，而是一组可预期的行为：释放可被设备感知、写入不会先撞上回收、恢复时搬运量可控。",
    "发行说明给的是“能力存在”，运维实践给的是“能力可用”；两者之间的差距，正是本节标题里“前提”二字的含义。",
    "本节至此为止。",
]

P963 = [
    "9.6.3 问能力模型进入系统时，扩展的代价落在哪里。9.0 的详细发行说明给出内核侧的两条事实。",
    "引文 A：内核支持 Capsicum 能力模式；Capsicum 是一组沙箱特性，能力模型中的“能力”就是文件描述符。",
    "A 段把权限单位从“用户身份”换成“已打开对象”：进程进入能力模式后，不能再按路径名打开新对象，只能使用既有的描述符。",
    "这把最小权限从策略层落到接口层——过去靠 chroot、jail 或撤权来限制，现在由内核在系统调用边界上强制。",
    "引文 B：CAPABILITIES 与 CAPABILITY_MODE 两个内核选项加入 GENERIC。",
    "B 段说明机制随默认内核可得，不需要自编内核；选项化又保留了裁剪可能，嵌入式或极小内核可以关闭。",
    "thesis 说“能力模型要求改造既有服务，扩展代价落在用户空间”——两条文本只证内核侧“支持”与“默认可用”，没有一句谈既有服务如何改造。",
    "事实上能力模型要求程序改变资源获取方式：启动时预先打开、运行期显式传递描述符、把“按名查找”改为“按能力使用”。这是用户空间的工作。",
    "发行说明未列改造清单，属编纂推断，须另证——例如哪些工具已 capsicum 化、casper 服务提供哪些能力，都要回源码与提交。",
    "另一条常被误读之处：Capsicum 是“可选能力”而非“强制模式”。内核提供机制，进程自行选择进入；因此代价不是全系统的迁移成本，而是愿意采用者的改造成本。",
    "这决定了扩展的节奏：先由少数高风险服务（网络守护进程、解析器、权限分离组件）试点，成熟后逐步推广，而不是一次性切换。",
    "与 9.6.1 的分工：9.6.1 记能力模式在系统中的位置（由进程属性改为显式授权），本节记扩展的代价与节奏。",
    "与 9.6.2 的呼应：9.6.2 记沙箱对进程模型的重塑，本节记重塑所需的用户空间投入——模型先立，改造成本随后显现。",
    "限度：两条文本不含任何性能数据与兼容性说明；“代价”的大小只能从接口变化的方向推断，不能从发行说明读出。",
    "另一条限度：能力模式与既有安全机制（jail、MAC、priv(9)）的关系，文本未述，须另查设计文档；把 Capsicum 当作替代品是过度解读。",
    "再补一层代价分析：能力模型的改造成本不是“改一个函数”，而是重构资源生命周期。程序必须把“用到时才打开”改成“启动时先取得”，再在组件之间显式传递描述符；对长期演化的守护进程，这往往牵动初始化顺序与权限分离结构。",
    "小结：内核侧的证据是“能力模式可用、选项进 GENERIC”；用户空间改造是机制推断，改造清单与成本须回源码与提交补证。",
    "从史学看，这条线索的价值在于展示安全模型的演进方式：不是宣布一个新范式，而是提供一个可选机制，让愿意付出改造成本的服务先走一步。",
    "对读者而言，需要记住的是“机制与代价分处两层”：内核给接口，用户空间付成本；把两层混为一谈，就会把“支持 Capsicum”误读为“系统整体安全模型已切换”。",
    "本节至此为止。",
]

P981 = [
    "9.8.1 问安装流程的定义权归谁。9.0 与 9.3 的两份官方文本给出发行工程侧的两条事实。",
    "引文 A：9.0 新增 bsdinstall 并集成进安装 ISO 镜像；sysinstall 仍可用于安装后配置。",
    "A 段是“换代以并存过渡完成”的直接证据：新安装器进入发行件，旧工具没有立刻退场，而是退到安装后配置的位置。",
    "引文 B：9.3 的 release.sh 与 release Makefile 改用 pkg(7) 填充 DVD 安装介质。",
    "B 段把安装介质的组装方式写进发行脚本：介质里放什么、由哪个工具填充，从此由发行工程链定义，而不是由安装器内部逻辑定义。",
    "thesis 说“安装与启动被写入系统定义，流程本身成为发行承诺的一部分”——两条文本支持“流程由发行工程定义”这一半，但“承诺”是编纂判断，须与发行说明的措辞分开。",
    "辨析之一：bsdinstall 的“集成”不等于“唯一”。9.0 时点 sysinstall 仍在，安装后配置仍可用；把 9.0 读成“安装器一刀切换”是过度解读。",
    "辨析之二：release.sh 用 pkg 填充 DVD，说明包管理已进入发行件组装环节；这与 9.1 起 pkg 成为基本系统外的主要包工具是同一方向的证据，但两者的制度含义不同——前者是发行工程，后者是包管理。",
    "与 9.1.1 的分工：9.1.1 记换代的分界点（bsdinstall 取代 sysinstall），本节记“定义权”落在哪一环——发行工程脚本与 ISO 组装。",
    "与 9.2.1 的呼应：9.2.1 把部署分为介质准备、安装与首次配置三段，本节记介质准备这一段的定义权归属。",
    "机制解释：ISO 是发行件，release.sh 决定其中有什么；安装器只是介质里的一件工具。因此“安装流程由谁定义”的答案不是安装器的代码，而是组装介质的发行脚本——这正是“流程成为发行承诺的一部分”的落点。",
    "与 9.1.3 的呼应：9.1.3 记旧安装器的退场步骤，本节记安装流程的定义权上移，两者是同一过程的两个面——退场是结果，定义权上移是机制。",
    "限度：两条文本只说明“谁组装介质、用什么工具”，未说安装流程的规范由谁批准、变更走什么程序；治理层面的证据须另找。",
    "另一条限度：“承诺”作为判断词比“定义”更强。发行说明是变更清单，不是政策文本；把“流程成为发行承诺”写成事实判断，须找安装流程文档或发行工程政策佐证，否则只能停在编纂判断。",
    "再一条限度：DVD 介质在 9.x 后期逐步让位于网络安装与镜像，定义权的对象（介质）本身在收缩；这一点在 9.7.1 另有交代。",
    "小结：安装流程的定义权在 9.x 由发行工程脚本承担——bsdinstall 进 ISO、release.sh 用 pkg 组装 DVD；流程成为发行件的一部分。",
    "从史学看，“定义权”比“功能列表”更能说明系统的成熟：当安装流程被写进发行脚本，它就与版本发布绑定，任何改动都要经过发行工程这一关。",
    "对读者而言，需要区分三类叙述：安装器的功能（9.1.x）、部署流程的环节（9.2.x）、流程的定义权（本节）；三者层次不同，混写会失焦。",
    "本节至此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b088）\n\n"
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


blk942 = [block("11552", b52, "CL-RM-%d" % cmin, "9.2 注记：ZFS TRIM 默认启用、四个 tunable 可调。", SRC1),
          block("11552", b52, "CL-RM-%d" % (cmin + 1), "9.2 注记：ZFS 支持 lz4 压缩。", SRC1)]
blk963 = [block("11550", b50, "CL-RM-%d" % (cmin + 2), "9.0 详细注记：内核支持 Capsicum 能力模式。", SRC2),
          block("11550", b50, "CL-RM-%d" % (cmin + 3), "9.0 详细注记：两个 Capsicum 内核选项加入 GENERIC。", SRC2)]
blk981 = [block("11550", b50, "CL-RM-%d" % (cmin + 4), "9.0 详细注记：bsdinstall 集成进安装 ISO。", SRC2),
          block("11543", b43, "CL-RM-%d" % (cmin + 5), "9.3 注记：release.sh 用 pkg(7) 填充 DVD 介质。", SRC3)]

write2(BASE + r"\9.4-高可用环境中的系统连续运行\9.4.2-故障切换的存储前提.md",
       "9.4.2", "9.4", "故障切换的存储前提",
       "ZFS 的压缩与 TRIM 支持改善切换后的恢复速度。",
       "2026-12-11 g6-b088 以 9.2 注记（ref 11552，L3）填充；TRIM 默认启用与 lz4 可用有据，恢复速度的量化属机制推断",
       P942, [q1, q2], blk942)

write2(BASE + r"\9.6-能力安全进入操作系统整体模型\9.6.3-安全模型的扩展代价.md",
       "9.6.3", "9.6", "安全模型的扩展代价",
       "能力模型要求改造既有服务，扩展代价落在用户空间。",
       "2026-12-11 g6-b088 以 9.0 详细注记（ref 11550，L3）填充；内核侧机制有据，用户空间改造清单属推断",
       P963, [q3, q4], blk963)

write2(BASE + r"\9.8-安装与启动流程作为系统定义的一部分\9.8.1-安装流程的定义权.md",
       "9.8.1", "9.8", "安装流程的定义权",
       "安装与启动被写入系统定义，流程本身成为发行承诺的一部分。",
       "2026-12-11 g6-b088 以 9.0 详细注记与 9.3 注记（ref 11550／11543，L3）填充；发行工程定义流程有据，“承诺”为编纂判断",
       P981, [q5, q6], blk981)

c.close()
r.close()
print("S3 完成：evidence 6、claim 6、md 3")
