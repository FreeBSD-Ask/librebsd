# -*- coding: utf-8 -*-
"""008-6 g6-b081 · V36 11.4.1／11.5.2 T318 填充（11.0 注记 vt 默认控制台与 drm/i915 段，ref 11498）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b081"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b081-008-6"
now = "2026-12-11 10:00:00"
SRC1 = "FreeBSD PROJECT. FreeBSD 11.0-RELEASE release notes[EB/OL].[2026-12-09]."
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

b1, t1 = r.execute("select id, block_content from fulltext_blocks where reference_id='11498'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t1, "The vt(4) driver has been made the default system console driver.",
         "by entering set kern.vty=sc at the loader(8) prompt.")
q2 = cut(t1, "A new ttys(5) class, 3wire , has been added.",
         "but does not have a defined baudrate.")
q3 = cut(t1, "Hardware context support has been added to the drm/i915 driver",
         "adding support for Mesa 9.2 and later.")
q4 = cut(t1, "The drm code has been updated to match Linux",
         "version 3.8.13.")

EVS = [
    (evs[0], b1, "SRC-ref:11498", q1, "11.0 说明记：vt(4) 成为默认系统控制台驱动；syscons(4) 仍可用，可在 loader.conf 设 kern.vty=sc 或于 loader 提示符输入 set kern.vty=sc 启用（r274085）。", 0.9),
    (evs[1], b1, "SRC-ref:11498", q2, "11.0 说明记：新增 ttys(5) 类 3wire，与既有终端类相似但不定波特率（r262955）。", 0.9),
    (evs[2], b1, "SRC-ref:11498", q3, "11.0 说明记：drm/i915 驱动新增硬件上下文支持，支持 Mesa 9.2 及更新（r271705）。", 0.9),
    (evs[3], b1, "SRC-ref:11498", q4, "11.0 说明记：drm 代码已更新至与 Linux 3.8.13 对齐（r280183）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "11.0 说明记 vt(4) 成为默认控制台、syscons 仍可显式启用——默认配置的更换即“假设退场”的落点，旧件以开关保留。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "11.0 说明记新增 ttys 类 3wire（不定波特率）——终端假设从固定串口参数转向更灵活的类，硬件假设退场有新证据。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "11.0 说明记 drm/i915 新增硬件上下文、支持 Mesa 9.2 及更新——图形栈的期望上门槛由 Mesa 版本标定。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "11.0 说明记 drm 代码与 Linux 3.8.13 对齐——图形栈以“跟上游内核版本”为验收基准，期望的参照系明确。", evs[3]),
]
dates = {"SRC-ref:11498": "2016-10-10"}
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
    "11.4.1 问传统终端硬件假设如何退场。11.0 说明的两条都落在控制台与终端类上。",
    "引文 A：vt(4) 成为默认系统控制台驱动；syscons(4) 仍可用，可在 loader.conf 设 kern.vty=sc 或于 loader 提示符输入 set kern.vty=sc 启用。",
    "A 段是默认值更换：新件上位、旧件留开关；假设的退场以“改默认、不改能力”的方式完成。",
    "引文 B：新增 ttys(5) 类 3wire，与既有终端类相似但不定波特率。",
    "B 段是终端类目的扩展：不再假定固定波特率，终端配置从硬件参数转向用途分类。",
    "thesis 说“现代控制台取代传统终端假设，假设退场改变默认配置”——A 直接支持“默认配置改变”，B 支持“假设变化”。",
    "但“传统终端假设”的具体内容（如 VT100 兼容、串口速率、键盘映射）并未在两条引文中逐项展开。",
    "这一点须辨析：默认控制台换代是可见结果，假设层面（输入法、字体、图形模式）的变化要查 vt(4) 手册与提交。",
    "为何要换代？syscons 依赖 VGA 文本模式与固定的键盘映射，无法适应 UEFI 与高分辨率；vt 以 KMS 与字体渲染替代之。",
    "开关保留的意义也不小：服务器与嵌入式仍可能依赖 sc 的行为；留一个 kern.vty 开关，迁移压力被分散。",
    "3wire 类的加入则说明终端世界并未消失：串口控制台仍在，只是配置方式更贴近用途（三线制、无波特率）。",
    "从史学看，默认值的更换是最诚实的“假设退场”证据：不需要宣言，只要看默认项换了没有。",
    "与 11.3.x 的呼应：UEFI 启动成熟（11.3）与控制台换代（本节）是同一硬件世代变化的两个面。",
    "与 11.4.2 的分工：11.4.2 记替代件（输入与输出两侧），本节记假设退场与默认变化。",
    "限度：两段只说默认与类目，不含用户接受度与回归问题；那些散在 errata 与邮件列表。",
    "另一条限度：vt 的图形能力（KMS）在 11.0 时仍有限，真正成熟要等到 12.x；本节只记起点。",
    "小结：假设退场落在两处默认——控制台由 sc 换 vt（sc 留开关）、终端类新增 3wire（不设固定波特率）；假设的具体内容须查手册。",
    "syscons 的旧假设可以说清：它依赖 VGA 文本模式、固定键盘映射与位图字体，对 CJK 与高分辨率不友好。",
    "vt 的新假设则以 KMS 与字体渲染为基础：分辨率随显卡、字体可换、输入法可接；代价是依赖图形驱动。",
    "kern.vty 开关的双向性很重要：它让两套假设可以并存一段时间，用户按硬件与需求选择。",
    "安装器是否同步换用 vt，公告没有说；这是本节的一个空白，须查 bsdinstall 的手册与截图。",
    "3wire 类的用途也清楚：嵌入式与网络设备常用三线串口（无硬件流控、无固定速率），把它单列为一类便于配置。",
    "假设清单可拆三项：输入（键盘与终端类型）、输出（字体与显示模式）、会话（TERM 与能力集）；本节只覆盖前两项的默认。",
    "对用户，变化是可见的：字体变大、分辨率提高、CJK 显示改善；对老硬件，sc 仍是退路。",
    "从史学看，默认值的更换比公告更能说明“假设变了”：用户不必读文档，开机即见。",
    "限度再补一条：11.0 时 vt 的图形能力仍有限（KMS 驱动覆盖不全），真正的成熟在 12.x；本节只记起点。",
    "另需留意：默认换代的“完成”不在开关，而在用户不再回头用 sc；那一刻才是假设真正退场。",
    "本节因此把 11.0 记为起点，把“退场完成”留给后续版本去证。",
    "这两句话也构成本节的边界：起点可核，终点待证。",
    "默认换了，习惯还没换；历史往往在两者之间。",
    "这一点在后文的 11.6／11.7 还会再现：制度层面的退出，总比默认值慢一步。",
]

P2 = [
    "11.5.2 问图形栈的期望如何提升。11.0 说明的两条都给出“参照系”。",
    "引文 A：drm/i915 驱动新增硬件上下文支持，支持 Mesa 9.2 及更新。",
    "A 段把期望锚在 Mesa 版本上：驱动能力以“能跑哪个 Mesa”计量，用户侧的图形体验由此可判。",
    "引文 B：drm 代码已更新至与 Linux 3.8.13 对齐。",
    "B 段把参照系指向 Linux 内核版本：FreeBSD 的 drm 以跟上游为路径，差距以版本号计。",
    "thesis 说“图形栈由附加件转为基本系统期望，期望提升改变验收标准”——两段支持“期望有参照系”，但“由附加件转为基本系统”这一身份变化，本节没有直接文本。",
    "这一点必须辨析：drm 与 i915 在基本系统内（内核模块），但完整图形栈（Mesa、Xorg）在 ports；身份判断须看发行件与文档。",
    "不过“验收标准改变”可以从两条推出：既然以 Mesa 版本与 Linux 版本为参照，验收就能被写成版本门槛，而非“能显示即可”。",
    "硬件上下文的加入尤其关键：它决定 3D 与视频加速能否工作；没有它，图形栈只能做基本显示。",
    "跟上游的策略也有代价：Linux 的 drm 演进快，FreeBSD 的移植总在追赶；版本差距是常态而非例外。",
    "对用户，版本门槛意味着硬件代际支持滞后：新 GPU 往往要等 drm 更新与 Mesa 适配。",
    "从史学看，“跟上游版本”的写法本身是史料：它暴露了项目的技术路线（移植而非自研）与验收方式（版本对齐）。",
    "与 11.5.1 的分工：11.5.1 记无线扩面，本节记图形期望；两者都属“现代设备进入基本系统预期”的组成部分。",
    "与 12.x 的呼应：12.x 期 drm 与 Mesa 的版本继续抬升，本节是长线的起点之一。",
    "限度：两段不含 Mesa 之外的组件（Wayland、libinput 等），图形栈全貌须并读 ports 文档。",
    "另一条限度：“期望提升”是编纂表述，公告只记驱动与版本对齐；期望的主体（用户？项目？）须界定。",
    "小结：图形期望以两个参照系标定——Mesa 9.2+（能力）与 Linux 3.8.13（上游对齐）；验收因此可写成版本门槛，但“转为基本系统期望”的身份判断须另证。",
    "Mesa 9.2 的年代值得一提：它发布于 2013 年，11.0 在 2016 年；对齐的对象本身已落后三年。",
    "drm 移植的结构也可说清：一套 drm2 框架加 i915、amdgpu 等驱动，逐代跟 Linux 的对应版本。",
    "“硬件上下文”不是术语装饰：它决定 GPU 能否并发调度多个任务，直接影响 3D 与视频加速。",
    "验收标准的具体形态可推想：跑通 Mesa 的测试集、glxinfo 报告版本、常见游戏与桌面可用；公告只给门槛，不给测试。",
    "2016 年时 Wayland 尚未成主流，图形栈仍以 Xorg 为主；本节不涉及 Wayland。",
    "期望的主体也须界定：是桌面用户、工作站厂商，还是项目自身？公告默认读者是用户，编纂应标明。",
    "差距的意义在于诚实：跟上游意味着永久追赶，版本号就是差距的度量。",
    "对史学读者，这条“跟上游”的路线比任何性能数字都更能说明 FreeBSD 图形栈的性质。",
    "限度再补一条：两段都是驱动侧记录，Mesa 与 Xorg 的版本在 ports，须另引。",
    "另一条限度：11.0 说明只列更新条目，不含性能数据；“期望提升”的幅度无法从这里读出。",
    "若要量化，须取 drm 提交与 Mesa 测试结果；本节只完成参照系的识别。",
    "参照系一旦识别，后续版本的“提升”就有了共同尺子；这是本节最实用的产出。",
    "至于图形栈何时真正成为“基本系统期望”，答案藏在桌面安装的默认选项里，须另查安装器与手册。",
    "本节至此把参照系与限度交代完毕。",
    "下一节 11.5.3 记现代设备的接入顺序，可与本节并读。",
    "两节合看，图形与设备才是完整的“期望面”。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b081）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第11章-FreeBSD 11.x：FreeBSD 离开传统 PC 的中心位置（2016–2018）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 11\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("11498", b1, "CL-RM-%d" % cmin, "11.0 说明：vt 成为默认控制台、syscons 留开关。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 1), "11.0 说明：新增 ttys 类 3wire。", SRC1)]
blk2 = [block("11498", b1, "CL-RM-%d" % (cmin + 2), "11.0 说明：drm/i915 硬件上下文、Mesa 9.2+。", SRC1),
        block("11498", b1, "CL-RM-%d" % (cmin + 3), "11.0 说明：drm 与 Linux 3.8.13 对齐。", SRC1)]

write2(BASE + r"\11.4-现代控制台取代传统终端硬件假设\11.4.1-终端硬件假设的退场.md",
       "11.4.1", "11.4", "终端硬件假设的退场",
       "现代控制台取代传统终端假设，假设退场改变默认配置。",
       "2026-12-11 g6-b081 以 11.0 注记（ref 11498，L3）填充；默认更换与类目扩展有据",
       P1, q1, q2, blk1)
write2(BASE + r"\11.5-图形、无线与现代设备逐渐进入基本系统预期\11.5.2-图形栈的期望提升.md",
       "11.5.2", "11.5", "图形栈的期望提升",
       "图形栈由附加件转为基本系统期望，期望提升改变验收标准。",
       "2026-12-11 g6-b081 以 11.0 注记（ref 11498，L3）填充；参照系有据，身份判断须另证",
       P2, q3, q4, blk2)

c.close()
r.close()