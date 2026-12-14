# -*- coding: utf-8 -*-
"""008-6 g6-b078 · V36 13.8.1／13.8.3 T318 填充（FreeBSD Platforms 页，ref 3920，此前 0 引用）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b078"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b078-008-6"
now = "2026-12-10 20:00:00"
SRC0 = "FreeBSD PROJECT. Platforms[EB/OL].[2026-12-09]."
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

b0, t0 = r.execute("select id, block_content from fulltext_blocks where reference_id='3920'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t0, "Here is a list of platforms supported by FreeBSD.",
         "32-bit ARMv6 armv6 Tier 3 Unsupported Unsupported")
q2 = cut(t0, "Unsupported Platforms These platforms were supported by older versions of FreeBSD.",
         "64-bit SPARCv9 sparc64 12.4")
q3 = cut(t0, "32-bit ARMv7 armv7 Tier 2 Tier 2 Tier 2",
         "32-bit PowerPC powerpc Tier 2 Unsupported Unsupported")
q4 = cut(t0, "64-bit PowerPC big-endian powerpc64 Tier 2 Tier 2 Tier 2",
         "64-bit RISC-V riscv64 Tier 2 Tier 2 Tier 2")

EVS = [
    (evs[0], b0, "SRC-ref:3920", q1, "Platforms 页的受支持平台表列 14.x／15.x／16.x 三列档位：amd64 与 aarch64 为 Tier 1；i386 为 Tier 2 后转 Unsupported；armv6 Tier 3 后转 Unsupported。", 0.9),
    (evs[1], b0, "SRC-ref:3920", q2, "Platforms 页的不受支持平台表列最后支持的发行：alpha 6.4、arm 12.4、armeb 11.4、ia64 10.4、MIPS 各变体 13.5、pc98 11.4、riscv64sf 13.5、sparc64 12.4。", 0.9),
    (evs[2], b0, "SRC-ref:3920", q3, "Platforms 页记 armv7 在 14.x／15.x／16.x 三列均为 Tier 2；powerpc 为 Tier 2 后转 Unsupported。", 0.9),
    (evs[3], b0, "SRC-ref:3920", q4, "Platforms 页记 powerpc64、powerpc64le 与 riscv64 在 14.x／15.x／16.x 三列均为 Tier 2。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "Platforms 页以三列档位固定各架构的支持强度：Tier 1（amd64／aarch64）与 Tier 2／3 的差异写在表里——边界以档位表形式确定。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "Platforms 页的不受支持表给出各平台最后支持的发行（如 MIPS 13.5、arm 12.4）——退出以“最后支持版本”记账，判据链的时序端有据。", evs[1]),
    ("CL-RM-%d" % (cmin + 2), "Platforms 页记 armv7 三列均 Tier 2、powerpc 由 Tier 2 转 Unsupported——支持结果在窗口内保持不变或单向退出，稳定性可核。", evs[2]),
    ("CL-RM-%d" % (cmin + 3), "Platforms 页记 powerpc64／powerpc64le／riscv64 三列均 Tier 2——三个周期不变，构成稳定性的直接证据。", evs[3]),
]
dates = {"SRC-ref:3920": "2026-05-08"}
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
    "13.8.1 问边界选择的判据链。Platforms 页给的是结果——档位与最后支持版本，判据则要从中反推。",
    "引文 A：受支持平台表列 14.x／15.x／16.x 三列档位：amd64 与 aarch64 为 Tier 1；i386 为 Tier 2 后转 Unsupported；armv6 Tier 3 后转 Unsupported。",
    "A 段是档位结果：同一张表把“现在支持谁、将来还支持谁”写在一起；边界因此是可读的表格，而非散落的公告。",
    "引文 B：不受支持平台表列最后支持的发行：alpha 6.4、arm 12.4、armeb 11.4、ia64 10.4、MIPS 各变体 13.5、pc98 11.4、riscv64sf 13.5、sparc64 12.4。",
    "B 段是退出账本：每个退出平台都有“最后支持版本”，时序因此可核。",
    "thesis 说“系统边界经由选择而确定，判据由维护成本与用户规模合成”——A、B 支持“经由选择”，但“维护成本与用户规模”两项判据并未写在页面上。",
    "这一点必须辨析：页面只有结果，没有评分表；判据是编纂从结果反推的框架，不能当作项目的自述。",
    "不过反推仍有依据：Tier 1 的承诺最重（安全公告、发行件、工具链），项目只给两个架构；这本身就说明资源有限、选择有取舍。",
    "i386 的轨迹最能说明问题：14.x 还是 Tier 2，15.x 转 Unsupported——用户规模下降与维护成本上升同时发生，结果就是退出。",
    "armv6 从 Tier 3 直接退出，连 Tier 2 的过渡都没有；档位越低，退出越干脆。",
    "不受支持表的“最后支持版本”设计也很讲究：它不给“已删除”这种模糊说法，而给一个可引用的版本号。",
    "对用户，这张表就是迁移依据：看到自己的平台在 15.x 列写 Unsupported，就知道该换硬件或留在旧分支。",
    "对项目，档位表是资源分配的公开展示：每个 Tier 都对应一份承诺，承诺越多，能给的平台越少。",
    "从史学看，档位表比发行说明更适合研究“边界”：它把多年决策压缩成一张可对照的表。",
    "与 13.7.1 的分工：13.7.1 记档位与清单两轨的写法，本节记判据链；前者是形态，后者是成因。",
    "限度：页面无判据说明、无决策记录；判据链只能反推，且“成本／规模”两项孰重孰轻无从判断。",
    "另一条限度：页面是 2026-05 的当前版，13.x 当时的档位须查存档版本。",
    "小结：判据链可由结果反推为“承诺强度×资源约束”——Tier 1 只给两个架构、低档平台直接退出、退出记最后支持版本；判据文本本身不在页面上。",
    "Tier 的分级本身是承诺分级：Tier 1 须提供安全公告、发行构建与工具链；Tier 2 承诺较弱；Tier 3 更弱。",
    "于是“边界”不是一条线，而是一组同心圆：圆心是 amd64 与 aarch64，向外是 Tier 2 的多个架构，再外是已退出者。",
    "i386 的轨迹与 14.1 的退役公告可互证：14.x 列 Tier 2，15.x 列 Unsupported，中间正好是 14.x 的整个生命周期。",
    "riscv64 的轨迹则相反：13.x 进入发行体系（见 13.3），14.x 起稳居 Tier 2，说明新平台可以在低档位站住。",
    "“用户规模”的可见代理指标包括 ports 构建覆盖、镜像发布、CI 测试；页面不列这些，但档位决定它们。",
    "“维护成本”的代理包括工具链支持、硬件可得性与开发者人数；同样不在页面上，只能从结果反推。",
    "判据链因此可写成三层：政治层（承诺分级）→工程层（测试与构建）→经济层（人力与硬件）；页面只展示第一层的结果。",
    "对研究者，这意味着不能把档位表当作判据表；它是判据作用后的沉淀，成因须另找材料。",
    "最后的提醒：三层判据的权重无法从页面读出，任何“成本占几成、规模占几成”的说法都属臆测。",
    "本节因此只给“链”的形状，不给“链”的系数。",
    "形状本身已够回答本节的问题：边界不是自然生成，而是被选择出来的。",
]

P2 = [
    "13.8.3 问选择结果是否稳定。Platforms 页的三列档位恰好是一份跨周期对照。",
    "引文 A：armv7 在 14.x／15.x／16.x 三列均为 Tier 2；powerpc 为 Tier 2 后转 Unsupported。",
    "A 段显示两种情形并存：保留者三列不变，退出者单向转 Unsupported。",
    "引文 B：powerpc64、powerpc64le 与 riscv64 在 14.x／15.x／16.x 三列均为 Tier 2。",
    "B 段是稳定性的直接证据：三个 64 位平台跨三个周期档位不动。",
    "thesis 说“选择结果在一至两个发行周期内保持稳定”——A、B 支持：稳定是常态，变动是例外。",
    "但“稳定”要分层看：Tier 1 与 Tier 2 的主力平台稳定，32 位平台则在退出；稳定与退出同时发生。",
    "这一点须辨析：把整张表读成“稳定”，会漏掉 i386／armv6／powerpc 的退出；稳定只属于被选中的平台。",
    "“Projected 16.x”这一列也值得注意：它把未来一版的档位提前写出，等于公开承诺；稳定因此是被预告的稳定。",
    "预告的好处是可预期：下游可据此规划；坏处是若 16.x 改变，项目要解释——承诺由此有了成本。",
    "从史学看，三列对照是难得的“跨周期面板数据”：它让“稳定”从形容词变成可数的列。",
    "与 13.7.1 的呼应：13.7.1 记 13.0 时点的档位变动（arm64 升 Tier-1），本节记 14.x 起的稳定；两节合看是“变—稳”的完整曲线。",
    "与 14.1.x 的呼应：14.x 的 32 位退役在表中表现为“Tier 2／3→Unsupported”，与 14.1 的公告互证。",
    "限度：三列只覆盖 14.x—16.x，13.x 的档位须查存档；更长的稳定性须等 17.x 列。",
    "另一条限度：稳定性是档位层面的；发行件、测试覆盖是否同样稳定，页面不载。",
    "小结：稳定性的证据是三列档位——主力平台跨三周期不变，低档平台单向退出；稳定与退出并存，“Projected 16.x”把稳定变成公开承诺。",
    "稳定性可用三种度量：档位不变、最后支持版本推后、平台集合不变；本节用第一种，最直接也最保守。",
    "armv7 的例子提示另一层：三列 Tier 2 看似稳定，但 15.x 已宣布它是最后的 32 位平台（见 15.7）；档位稳定不等于寿命无限。",
    "powerpc64 与 powerpc64le 的稳定更值得注意：它们规模不大，却连续三列 Tier 2——说明用户规模不是唯一判据。",
    "riscv64 同样：新平台一进入就 Tier 2 并保持，稳定来自“被选中”，而非历史积淀。",
    "“Projected 16.x”这一列的写法有方法论意味：它把预测放进官方表格，等于用承诺约束未来。",
    "预告也有风险：若 16.x 实际改变档位，表格就要改，承诺的信用会受损；项目愿意承担这个风险。",
    "从史学看，这张三列表是难得的跨周期面板：同一对象、同一指标、连续三期，稳定性因此可量化。",
    "但稳定不等于静止：i386／armv6／powerpc 在同一张表里退出，说明“稳定”只描述被保留的部分。",
    "这也提示一种读法：看稳定性，先看哪些行三列相同；看变化，先看哪些行出现 Unsupported。",
    "对下游，稳定的档位意味着可规划：选 Tier 2 平台，至少三个周期内不必担心突然消失。",
    "限度：17.x 尚未列出，稳定的上限未知；本节只能说到 16.x 的预告为止。",
    "另有一条限度：稳定性的判断以“档位”为单位，测试覆盖与发行件是否同样稳定，表里看不出。",
    "若要做更强的稳定性论证，须把档位表与各版发行件清单、CI 矩阵逐年对照；那是另一项工作。",
    "本节的结论因此限定在档位层：哪些行三列相同，哪些行退出；这就是“稳定”的全部可核内容。",
    "对编纂者，这也是一种自律：能用表格证明的，不写成叙事；表格证不了的，标为推断。",
    "三列表放在这里，读者可自行数行核对；本节不代读数，只指出读法。",
    "若日后 17.x 列加入，本节的方法仍适用：比较同行的列值即可。",
    "方法的可复用，比结论的具体值更重要。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-10 V36 补证批 b078）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第13章-FreeBSD 13.x：现代 FreeBSD 的基本轮廓定型（2021–2023）\13.8-现代系统边界如何经由选择而确定"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 13\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3920", b0, "CL-RM-%d" % cmin, "Platforms 页：三列档位（amd64／aarch64 Tier 1；i386／armv6 退出）。", SRC0),
        block("3920", b0, "CL-RM-%d" % (cmin + 1), "Platforms 页：不受支持平台与最后支持版本（MIPS 13.5 等）。", SRC0)]
blk2 = [block("3920", b0, "CL-RM-%d" % (cmin + 2), "Platforms 页：armv7 三列 Tier 2、powerpc 转 Unsupported。", SRC0),
        block("3920", b0, "CL-RM-%d" % (cmin + 3), "Platforms 页：powerpc64／le 与 riscv64 三列 Tier 2。", SRC0)]

write2(BASE + r"\13.8.1-边界选择的判据链.md",
       "13.8.1", "13.8", "边界选择的判据链",
       "系统边界经由选择而确定，判据由维护成本与用户规模合成。",
       "2026-12-10 g6-b078 以 Platforms 页（ref 3920，L3）填充；档位与最后版本有据，判据文本无据",
       P1, q1, q2, blk1)
write2(BASE + r"\13.8.3-选择结果的稳定性.md",
       "13.8.3", "13.8", "选择结果的稳定性",
       "选择结果在一至两个发行周期内保持稳定。",
       "2026-12-10 g6-b078 以 Platforms 页（ref 3920，L3）填充；三列不变有据，稳定与退出并存",
       P2, q3, q4, blk2)

c.close()
r.close()