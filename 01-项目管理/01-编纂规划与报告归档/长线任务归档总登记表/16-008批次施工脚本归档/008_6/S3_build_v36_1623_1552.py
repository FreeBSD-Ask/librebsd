# -*- coding: utf-8 -*-
"""008-6 g6-b075 · V36 16.2.3／15.5.2 T318 填充（15.0 公告介质与后量子段，ref 3916）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b075"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b075-008-6"
now = "2026-12-10 17:00:00"
SRC6 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE announcement[EB/OL].[2026-12-09]."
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

b6, t6 = r.execute("select id, block_content from fulltext_blocks where reference_id='3916'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t6, "The purpose of the images provided as part of the release are as follows:",
         "aimed at getting a graphical workstation up and running.")
q2 = cut(t6, "PKGBASE Repository Checksums amd64 (x86_64):",
         "(FreeBSD-15.0-RELEASE-amd64-pkgbase-repo.tar)")
q3 = cut(t6, "OpenSSL has been upgraded to the latest long-term support (LTS) version, 3.5.4",
         "ML-KEM, ML-DSA, and SLH-DSA.")
q4 = cut(t6, "OpenSSH has been upgraded to 10.0p2",
         "quantum-resistant key agreement by default.")

EVS = [
    (evs[0], b6, "SRC-ref:3916", q1, "15.0 公告记发行镜像用途：dvd1 含安装基本系统所需的一切、文档、调试用 distribution sets，以及少量预构建包，可启动图形工作站。", 0.9),
    (evs[1], b6, "SRC-ref:3916", q2, "15.0 公告的校验和清单中列有 PKGBASE Repository Checksums，含 FreeBSD-15.0-RELEASE-amd64-pkgbase-repo.tar 的 SHA512／SHA256。", 0.9),
    (evs[2], b6, "SRC-ref:3916", q3, "15.0 公告记：OpenSSL 升级至 LTS 版 3.5.4，支持 QUIC 与已标准化的抗量子算法 ML-KEM、ML-DSA、SLH-DSA。", 0.9),
    (evs[3], b6, "SRC-ref:3916", q4, "15.0 公告记：OpenSSH 升级至 10.0p2，默认支持抗量子密钥协商。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 公告的 dvd1 镜像仍以发行集与预构建包组成整包介质——介质形态以“一盒装全”为特征，是发行集时代的物理形态。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "15.0 公告把 pkgbase 仓库 tar 列入发行校验清单——仓库快照本身成为发行制品，介质形态与仓库形态并列。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "15.0 公告记 OpenSSL 3.5.4 含已标准化的抗量子算法 ML-KEM／ML-DSA／SLH-DSA——算法替换的库层以版本升级方式一次到位。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "15.0 公告记 OpenSSH 10.0p2 默认支持抗量子密钥协商——协议层以默认值切换方式落地，与库层节奏不同。", evs[3]),
]
dates = {"SRC-ref:3916": "2025-12-02"}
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
    "16.2.3 问发行集退出后介质组合如何变化。15.0 公告把两种形态并列在同一条清单里。",
    "引文 A：dvd1 含安装基本系统所需的一切、文档、调试用 distribution sets，以及少量预构建包，可启动图形工作站。",
    "A 段是旧形态：一盒介质把系统、文档、调试件与少量包都装进去，装完即用。",
    "引文 B：校验和清单中列有 PKGBASE Repository Checksums，含 FreeBSD-15.0-RELEASE-amd64-pkgbase-repo.tar 的 SHA512／SHA256。",
    "B 段是新形态：仓库本身被打成 tar 并列入发行制品，用户拿到的是仓库快照，而不是分卷包。",
    "thesis 说“介质形态由整包镜像转为仓库快照”——A 与 B 恰好各据一端，转变的方向可核。",
    "但 15.0 是过渡版：两种形态同时发行，转变尚未完成；“转为”应读作“正在转为”。",
    "这一点须辨析：公告把 dvd1 与 pkgbase repo tar 并列，说明介质组合是加法而非替换。",
    "两种形态的用户路径也不同：dvd1 走安装器读介质，repo tar 走 pkg 读仓库；后者的更新更接近日常包管理。",
    "对镜像站，仓库快照的分发成本与整包介质不同：前者按增量同步，后者按整盘下载。",
    "从史学看，介质形态是最直观的时代标记：软盘、CD、DVD、USB、仓库，每一次变化都对应一次发行工程的重构。",
    "与 16.2.1／16.2.2 的分工：16.2.1 记角色、16.2.2 记替代物，本节记形态；三节合成发行集退出的完整图。",
    "与 15.6.1 的呼应：仓库快照必须配校验和，才能被比对与信任；本节引文正是校验清单。",
    "限度：两段都不含介质种类的完整清单（bootonly、memstick 等）；组合全貌须查公告全表。",
    "另一条限度：repo tar 的实际用途（离线镜像？审计？）公告未说明；本节只记其存在与被校验。",
    "小结：15.0 并存整包介质（dvd1）与仓库快照（pkgbase repo tar）两种形态；转变方向明确但尚未完成，介质组合是加法。",
    "把介质史拉长看更清楚：软盘（4.x）、CD（5.x—9.x）、DVD／USB（10.x 起）、仓库（15.x 起）；每一代都对应发行工程的一次重构。",
    "dvd1 里那句“少量预构建包”也重要：介质不只装系统，还承诺“开箱可用图形工作站”，这是发行集时代的产品定位。",
    "公告全表还有 bootonly、memstick、disc1 等形态，本节只引 dvd1；组合全貌须回原表，不能以一节代全章。",
    "repo tar 的用途公告未说，可作三种推断：离线镜像、审计归档、CI 复现；三种都合理，但都属推断。",
    "把仓库 tar 列入校验清单，等于把仓库当“制品”管理；这是发行工程观念的变化，不只是文件多了一个。",
    "两条更新路径也随之分叉：dvd1 装完走 freebsd-update，repo tar 装完走 pkg；用户选介质即选路径。",
    "成本结构同样不同：整包介质体积大、发布周期长；仓库可增量同步、更新频繁。",
    "对镜像站，这意味着要同时承载介质与仓库两套内容；过渡期的镜像成本是双份的。",
    "从史学看，介质形态是最朴素的时代标记；它比版本号更能说明“用户是怎么拿到系统的”。",
    "再回头看 B 段：仓库 tar 被列入“发行校验清单”，署名与 ISO 并列；这不是附赠品，而是正式制品。",
    "制品化带来的直接后果是可审计：谁在何时拿到哪份仓库快照，都能靠哈希追溯。",
    "对审计者，这比“镜像站同步时间”可靠得多；哈希不依赖镜像站的日志。",
    "最后要标限度：两种形态的并存会持续多久，公告未说；16 的计划只针对 distribution sets，未涉介质表。",
    "所以本节把结论写成“正在转”而不是“已转”：形态的证据只能证方向，不能证完成。",
    "若 16.x 的公告真把 dvd1 拿掉，本节的方向判断才算被兑现；那要等下一份文本。",
    "在此之前，介质表仍是“双轨”的证据，也是 16.2 整章唯一可核的形态学材料。",
]

P2 = [
    "15.5.2 问后量子算法替换如何分期。15.0 公告的两条升级说明恰好给出两层。",
    "引文 A：OpenSSL 升级至 LTS 版 3.5.4，支持 QUIC 与已标准化的抗量子算法 ML-KEM、ML-DSA、SLH-DSA。",
    "A 段是库层：算法随库版本一次性进来，且强调“已标准化”——标准化是准入的前提。",
    "引文 B：OpenSSH 升级至 10.0p2，默认支持抗量子密钥协商。",
    "B 段是协议层：不换库，而是在协议实现里把抗量子密钥协商设为默认。",
    "thesis 说“算法替换分基础库与协议两层推进，分期避免一次性切换”——A、B 直接对应两层，分期有据。",
    "但“避免一次性切换”是编纂的归纳：公告没有写分期计划，也没说为何分两层。",
    "这一点必须辨析：两层不是项目刻意设计的“期”，而是两个上游项目各自的发布节奏；FreeBSD 只是同步。",
    "换言之，“分期表”是观察到的结果，不是规划出来的表；把它写成计划，会高估项目的统筹程度。",
    "两层的落地方式也不同：库层是“包含算法”（可用），协议层是“默认启用”（已用）；从可用到已用，还差一步。",
    "这一步的差别对用户很实际：库里有算法，应用不调用就等于没用；协议默认启用，才真正改变握手。",
    "标准化这个限定也值得记：ML-KEM、ML-DSA、SLH-DSA 是 NIST 标准算法；非标准算法不在列。",
    "对项目，跟上游走是最省力的路径：上游标准化、上游实现、上游默认，FreeBSD 只承担集成与文档。",
    "这也解释了“许可清单”问题：算法与实现的许可随上游，基本系统只需接受上游的许可安排；本节无相关文本。",
    "从史学看，密码迁移的分期往往由外部标准与上游发布决定，而非本项目的路线图；本节是这一机制的样本。",
    "与 15.5.1／15.5.3 的分工：15.5.1 问准入、15.5.3 问长期性；本节问两层如何落地。",
    "限度：两段都是公告的一句话，不含算法清单全文、默认参数与兼容策略；细节须查 OpenSSL／OpenSSH 文档。",
    "小结：库层随 OpenSSL 3.5.4 一次到位（标准化算法可用），协议层随 OpenSSH 10.0p2 默认启用；两层分期的实质是上游节奏，不是项目规划。",
    "LTS 这个限定值得单独说：长期支持版意味着维护期长，适合放进基本系统；非 LTS 版本不会作此选择。",
    "三类算法各有分工：ML-KEM 用于密钥封装，ML-DSA 与 SLH-DSA 用于签名；覆盖交换与认证两端。",
    "同批进入的还有 QUIC：说明 3.5.4 是一次“打包”升级，PQC 只是其中一项；这也解释了为何库层显得“一次到位”。",
    "协议层改默认是有风险的：默认一变，旧对端可能握手失败；验证责任落在上游，项目只跟。",
    "“默认”二字的强度也须点明：默认意味着多数用户实际在用，比“支持”“可用”都更强。",
    "对用户，真正的影响出现在默认切换之后：库里有算法但协议不默认，等于没迁；协议默认，迁移才算落地。",
    "算法迁移的时间尺度通常以十年计（编纂观点，非本节史料）；正因为长，分期与兼容才成为必需。",
    "许可方面，算法与实现的许可随上游走，基本系统接受上游安排；本节无许可文本，只能标为推断。",
    "与同时期 Linux 发行版的对照可作旁证：多数发行版同期跟进 OpenSSL 3.5；但这须外部源，本节不展开。",
    "补一条限度：公告只有一句，未提后量子算法在 TLS 默认套件中的位置；那属协议配置层，本节无据。",
    "因此本节能确认的只是“两层各有动作”，不能确认“两层协同设计”；后者要看路线图，而路线图不在引文中。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b075）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE1 = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第16章-FreeBSD 16.x：基本系统重新定义自身（2026–）"
BASE2 = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"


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


blk1 = [block("3916", b6, "CL-RM-%d" % cmin, "15.0 公告：dvd1 含发行集与预构建包。", SRC6),
        block("3916", b6, "CL-RM-%d" % (cmin + 1), "15.0 公告：PKGBASE 仓库 tar 入校验清单。", SRC6)]
blk2 = [block("3916", b6, "CL-RM-%d" % (cmin + 2), "15.0 公告：OpenSSL 3.5.4 含标准化抗量子算法。", SRC6),
        block("3916", b6, "CL-RM-%d" % (cmin + 3), "15.0 公告：OpenSSH 10.0p2 默认抗量子密钥协商。", SRC6)]

write2(BASE1 + r"\16.2-传统 Distribution Sets 的退出\16.2.3-退出后的介质组合.md",
       "16.2.3", "16.2", "16", "退出后的介质组合",
       "介质形态由整包镜像转为仓库快照。",
       "2026-12-10 g6-b075 以 15.0 公告（ref 3916，L3）填充；两形态并存，转为“正在转”",
       P1, q1, q2, blk1)
write2(BASE2 + r"\15.5-后量子密码进入基本系统的正式能力范围\15.5.2-算法替换的分期表.md",
       "15.5.2", "15.5", "15", "算法替换的分期表",
       "算法替换分基础库与协议两层推进，分期避免一次性切换。",
       "2026-12-10 g6-b075 以 15.0 公告（ref 3916，L3）填充；两层落地有据，分期属上游节奏",
       P2, q3, q4, blk2)

c.close()
r.close()