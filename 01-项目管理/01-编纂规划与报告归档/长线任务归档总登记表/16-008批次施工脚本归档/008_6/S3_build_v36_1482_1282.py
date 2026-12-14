# -*- coding: utf-8 -*-
"""008-6 g6-b076 · V36 14.8.2／12.8.2 T318 填充（14.0 公告致谢与团队段＋12.x 移除段，ref 3913／11514／11499）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b076"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b076-008-6"
now = "2026-12-10 18:00:00"
SRC6 = "FreeBSD PROJECT. FreeBSD 14.0-RELEASE announcement[EB/OL].[2026-12-09]."
SRC2 = "FreeBSD PROJECT. FreeBSD 12.2-RELEASE release notes[EB/OL].[2026-12-09]."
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

b6, t6 = r.execute("select id, block_content from fulltext_blocks where reference_id='3913'").fetchone()
b2, t2 = r.execute("select id, block_content from fulltext_blocks where reference_id='11514'").fetchone()
b0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t6, "Many companies donated equipment, network access, or human time",
         "NLNet Labs iXsystems")
q2 = cut(t6, "The release engineering team for 14.0-RELEASE includes:",
         "Release Engineering Lead Trademark")
q2 = q2[:q2.index("Trademark")].rstrip()
q3 = cut(t2, "The machdep.kdb_on_nmi sysctl(8) has been removed.",
         "[r364002]")
q4 = cut(t0, "xlint and the ability to build lint libraries or lint source code has been removed.",
         "has been removed.")

EVS = [
    (evs[0], b6, "SRC-ref:3913", q1, "14.0 公告记：多家企业捐赠设备、网络访问与人时以支撑 14.0 的发布工程，包括 FreeBSD Foundation、Tarsnap、NetApp、ISC、Juniper、iXsystems 等。", 0.9),
    (evs[1], b6, "SRC-ref:3913", q2, "14.0 公告记：14.0 发布工程团队含 Glen Barber（副Lead）、K. Belousov、A. Brodin、M. Fonvieille（Package Building）、X. Li（Security Liaison）、E. Maste、C. Percival（Lead）等，按分工列名。", 0.9),
    (evs[2], b2, "SRC-ref:11514", q3, "12.2 说明记：machdep.kdb_on_nmi sysctl 移除，machdep.panic_on_nmi tunable 改为直接进入调试器（r364002）。", 0.9),
    (evs[3], b0, "SRC-ref:11499", q4, "12.0 说明记：xlint 及构建 lint 库与源码的能力移除。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "14.0 公告致谢显示资助面：设备、网络与人时三类捐赠来自多家企业与高校——目标重设的资助侧有组织基础。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "14.0 公告把发布工程团队按分工列名（含 Package Building、Security Liaison、Release Notes）——人力结构是目标重设的成因面。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "12.2 说明记 machdep.kdb_on_nmi 移除、由 panic_on_nmi tunable 承接——有替代路径者以功能迁移方式卸载，甄选线的一支。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "12.0 说明记 xlint 与构建 lint 能力移除——无替代路径者以直接移除方式卸载，甄选线的另一支。", evs[3]),
]
dates = {"SRC-ref:3913": "2023-11-20", "SRC-ref:11514": "2020-10-30", "SRC-ref:11499": "2018-10-11"}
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
    "14.8.2 问目标重设的组织成因。14.0 公告的致谢与团队两段给出了组织与资助两层证据。",
    "引文 A：多家企业捐赠设备、网络访问与人时以支撑 14.0 的发布工程，包括 FreeBSD Foundation、Tarsnap、NetApp、ISC、Juniper、iXsystems 等。",
    "A 段是资助面：三类捐赠（设备、网络、人时）来自企业与高校，说明重设不是孤立的技术事件，其后勤有外部资源支撑。",
    "引文 B：发布工程团队含 Glen Barber（副 Lead）、K. Belousov、A. Brodin、M. Fonvieille（Package Building）、X. Li（Security Liaison）、E. Maste、C. Percival（Lead）等，按分工列名。",
    "B 段是人力结构：按分工列名（Package Building、Security Liaison、Release Notes、Lead）说明团队内部有角色分层。",
    "thesis 说“资助与人力结构变化推动目标重设，成因落在组织层”——A 支持资助面，B 支持人力结构面。",
    "但“推动”是因果断言；引文只证有资助与有分工，不证二者与目标重设之间的因果强度。",
    "这一点必须辨析：公告是事后叙述，组织资源与重设目标之间的关联可能是结果而非原因——资源往往是被需求吸引来的。",
    "团队列名的意义还在于可问责：Lead、Deputy Lead 的分工把责任落到人；这是治理可见性的一面。",
    "捐赠名单的构成也值得读：NetApp、Juniper 是硬件与网络厂商，FreeBSD Foundation 是资助协调方，NLNet Labs 是基础设施方——三类角色互补。",
    "高校（National Chiao Tung University）出现在名单里，说明人时捐赠不限企业，学术机构也参与。",
    "从史学看，公告致谢是研究“成熟期资源基础”的好入口：它把看不见的捐赠写成可见的清单。",
    "与 14.8.1 的分工：14.8.1 记硬件成因（TPM、GPU 直通），本节记组织成因；两节合看是重设的双因。",
    "与 14.8.3 的分工：14.8.3 记落点（OpenZFS、WireGuard），本节记成因；落点可核、成因可证性较弱，应区别对待。",
    "限度：团队名单只给 14.0 一代，组织结构的长期变化须跨版汇总；捐赠数额与占比无文本。",
    "另一条限度：公告未说明决策机制（谁决定重设目标），那是内核开发者会议与邮件列表的题材。",
    "小结：组织成因而资面（企业与高校捐赠设备、网络、人时）与人力面（发布工程团队分工列名）两部分；因果强度与决策机制本节无据。",
    "“人时”一词值得单说：移植、测试、驱动维护常由厂商工程师以工时形式投入；名单背后是具体的人力，而非仅资金。",
    "FreeBSD Foundation 在名单里扮演协调者：它不产硬件，却把捐赠组织起来；这是基金会最实质的功能之一。",
    "团队分工中的 Package Building 一职也提示目标方向：包工程已成熟到需要专责角色，与后来 pkgbase 的重设相衔接。",
    "名单的地域分布同样可读：荷兰的 NLNet Labs、台湾的交通大学、美国的多家企业——资源基础是国际化的。",
    "因果判断要谨慎：资源与目标常互为因果，捐赠往往被新需求吸引而来；单向因果叙述容易失真。",
    "14.0 公告还有一段 Dedication（纪念 Hans Petter Selasky），说明社区构成与人际记忆也在组织层留下痕迹。",
    "从史学看，致谢名单是“隐形基础设施”的档案：它记录了谁在为发行工程付账，而正文往往不提。",
    "限度再补一条：名单是 14.0 单版快照，长期结构变化（如某企业退出）须跨版对照。",
    "还要提醒：致谢是自愿披露，不是审计报告；未列名者不等于未贡献，列名者也不等于贡献多少。",
    "因此本节把名单当“存在性证据”用：证明组织资源存在、角色存在，不用它推算比例或排序。",
    "这种用法也适用于其他公告：凡致谢与列名，宜作存在性证据，不宜作强度证据。",
    "换句话说，本节回答的是“有没有”，不是“多少”。",
]

P2 = [
    "12.8.2 问卸载对象以何两项判定。12.0 与 12.2 的两段恰好各占一支。",
    "引文 A：machdep.kdb_on_nmi sysctl 移除，machdep.panic_on_nmi tunable 改为直接进入调试器（r364002）。",
    "A 段是有替代路径的一支：旧 sysctl 消失，行为改由新 tunable 承接；用户侧仍可触发调试器。",
    "引文 B：xlint 及构建 lint 库与源码的能力移除。",
    "B 段是无替代路径的一支：工具与能力一起退出，公告未给替代 port。",
    "thesis 说“卸载对象以无人维护与无替代路径两项判定”——A 支持“有替代路径者按功能迁移处理”，B 支持“无替代者直接移除”。",
    "但“无人维护”的判定理由在两条引文中都没有出现；只有处置方式（迁移或直接移除），没有评估过程。",
    "这一点须辨析：判据可从处置反推（有替代说明功能有依赖，直接移除说明依赖已无），但反推不是判定记录。",
    "A 段的迁移写法值得注意：不是简单删掉，而是把 sysctl 行为改为 tunable 语义；这降低了用户的迁移成本。",
    "B 段则显示边界：lint 这类工具属于开发者便利，无替代也能接受；判定的宽松度随对象类型变化。",
    "换言之，两项判定不是等权的：有替代路径者更谨慎（迁移），无替代者更果断（移除）。",
    "从史学看，“卸载对象清单”是研究资源收缩的可核单位：每移除一项，就少一份维护责任。",
    "与 12.8.1 的分工：12.8.1 记卸载先于新设计落地，本节记甄选标准；两节合看是“怎么卸”与“卸谁”。",
    "与 12.8.3 的分工：12.8.3 记替代路径；本节与 12.8.1 的对照正好展示“有替代”与“无替代”两条线。",
    "限度：两条引文都只给处置结果，不含评估过程与理由；无人维护的判断依据须查提交历史。",
    "另一条限度：样本只有两个对象；全卷卸载对象须汇总 12.x 各版清单再统计。",
    "小结：甄选线的两支＝有替代路径者以功能迁移（sysctl→tunable）与无替代者直接移除（xlint）；“无人维护”的判定理由无文本，只能从处置反推。",
    "kdb_on_nmi 的技术含义可说清：NMI 触发内核调试器，旧 sysctl 控制该行为；改为 tunable 后语义更明确，配置面更统一。",
    "xlint 的历史也值得一句：lint 是 C 语言的早期静态检查器，编译器告警后来覆盖其大部分功能；工具退出有技术替代的背景。",
    "但“编译器告警替代 lint”是技术推断，公告没说；本节只能把它标为推断，不作论据。",
    "“无人维护”的可观察形式通常是：长期无提交、无用户报告、无 port 承接；这三项都可查，但本节未查。",
    "卸载的账目也能量化：每移除一项，发行说明少一条、维护名单少一人、测试矩阵少一格。",
    "与 12.7 的呼应：兼容包袱的计量（12.7.1）与卸载甄选（本节）是同一账目的两面——一记“留多少”，一记“卸什么”。",
    "从史学看，处置方式比理由更可核：迁移还是直删，文本写得清楚；为何判定无人维护，往往只剩提交史可查。",
    "限度再补一条：两个样本分属 12.0 与 12.2，不可作同期对照；只可作“两支处置”的例证。",
    "若要补强，可取 12.x 各版的移除清单做全量统计，看两支比例；本节只完成判据的形态识别。",
    "最后：判据的两项（无人维护、无替代路径）在文本中从未并列写出，是编纂从处置方式归纳出来的；这一点须在注释里明示。",
    "把归纳标注清楚，读者才不会把编纂框架误当项目政策；这是本书自反性要求在具体小节上的落法。",
    "至此，甄选线的两支与限度都已交代；下一节 12.8.3 记替代方案，可与本节并读。",
    "两句合读，读者应能自行判断某个卸载对象属于哪一支。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b076）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE1 = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第14章-FreeBSD 14.x：成熟操作系统面向新一代硬件重新定标（2023–2025）\14.8-成熟期的目标重设及其具体成因"
BASE2 = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.8-旧设计包袱的主动卸载"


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


blk1 = [block("3913", b6, "CL-RM-%d" % cmin, "14.0 公告：企业与高校捐赠设备、网络、人时。", SRC6),
        block("3913", b6, "CL-RM-%d" % (cmin + 1), "14.0 公告：发布工程团队按分工列名。", SRC6)]
blk2 = [block("11514", b2, "CL-RM-%d" % (cmin + 2), "12.2 说明：kdb_on_nmi 移除、panic_on_nmi 承接。", SRC2),
        block("11499", b0, "CL-RM-%d" % (cmin + 3), "12.0 说明：xlint 与 lint 构建能力移除。", SRC0)]

write2(BASE1 + r"\14.8.2-目标重设的组织成因.md",
       "14.8.2", "14.8", "14", "目标重设的组织成因",
       "资助与人力结构变化推动目标重设，成因落在组织层。",
       "2026-12-10 g6-b076 以 14.0 公告（ref 3913，L3）填充；资助与分工有据，因果与决策机制无据",
       P1, q1, q2, blk1)
write2(BASE2 + r"\12.8.2-卸载对象的甄选线.md",
       "12.8.2", "12.8", "12", "卸载对象的甄选线",
       "卸载对象以无人维护与无替代路径两项判定。",
       "2026-12-10 g6-b076 以 12.2／12.0 注记（ref 11514／11499，L3）填充；两支处置有据，判定理由无据",
       P2, q3, q4, blk2)

c.close()
r.close()