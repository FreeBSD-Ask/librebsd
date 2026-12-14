# -*- coding: utf-8 -*-
"""008-6 g6-b087 · V36 15.6.3 T318 填充（15.0 公告/注记无特权构建＋跨平台 checksum 一致，ref 3916／3917）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b087"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b087-008-6"
now = "2026-12-11 19:00:00"
SRC1 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE announcement[EB/OL].[2026-12-10]."
SRC2 = "FreeBSD PROJECT. FreeBSD 15.0-RELEASE release notes[EB/OL].[2026-12-10]."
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
                        "--tag", TAG, "--session", SESSION, "--count", "2"])
    info = json.loads(out[out.index("{"):])
    assert info.get("ok") is True, ("acquire failed", info, err)
    cmin, cmax = int(info["min_claim_id"]), int(info["max_claim_id"])
    assert cmax - cmin == 1, (cmin, cmax)
    print("lock ok", cmin, cmax)

rc, out, err = run([DBTOOL, "audit", "guard", "--db", "historical_claims"])
assert rc == 0, ("guard FAIL", out[-2000:], err[-1000:])
print("guard PASS")

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence where evidence_id like 'EV-SUP-%'").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 3)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
SKIP_DB = os.environ.get("SKIP_DB") == "1"
if not SKIP_DB:
    for i in range(2):
        cid = "CL-RM-%d" % (cmin + i)
        assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

b16, t16 = r.execute("select id, block_content from fulltext_blocks where reference_id='3916'").fetchone()
b17, t17 = r.execute("select id, block_content from fulltext_blocks where reference_id='3917'").fetchone()


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "Â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut(t16, "The FreeBSD 15.0 release artifacts (install images, VM images, etc.) were all generated without requiring root privilege.",
         "without requiring root privilege.")
q2 = cut(t17, "As these are architecture-independent files, the checksums will match on all platforms.",
         "on all platforms.")

EVS = [
    (evs[0], b16, "SRC-ref:3916", q1, "15.0 公告记：15.0 全部发行制品（安装镜像、VM 镜像等）均在无需 root 权限下生成。", 0.9),
    (evs[1], b17, "SRC-ref:3917", q2, "15.0 注记记：因属架构无关文件，其校验和在各平台一致。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "15.0 公告记发行制品在无 root 权限下生成——构建环境去特权化，是复现性工程底座的可见表现。", evs[0]),
    ("CL-RM-%d" % (cmin + 1), "15.0 注记记架构无关文件校验和各平台一致——跨平台可复现由校验和比对验证，可核。", evs[1]),
]
dates = {"SRC-ref:3916": "2025-12-02", "SRC-ref:3917": "2025-12-02"}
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
    "15.6.3 问复现性的工程底座由什么构成。15.x 的两份官方文本各给一侧。",
    "引文 A：15.0 全部发行制品（安装镜像、VM 镜像等）均在无需 root 权限下生成。",
    "A 段是构建环境的去特权化：制品不需要 root 即可生成，意味着构建过程不依赖特权环境，可被普通用户重跑。",
    "引文 B：因属架构无关文件，其校验和在各平台一致。",
    "B 段是可复现性的验收：跨平台校验和一致，说明产物在确定性意义上可复现，可被独立比对验证。",
    "thesis 说“复现性要求工具链版本可锁，前提由提交与构建记录提供”——两条给出的是复现性的“外部表现”（无特权构建、跨平台校验和一致），而非“工具链版本可锁”这一内部机制。",
    "这一点必须辨析：“工具链版本可锁”的具体做法（如锁 rustc／clang 版本、固定 SOURCE_DATE_EPOCH）两份文本未直接列出，须另查构建文档与提交。",
    "可说的是：无 root 构建＋跨平台校验和一致，是复现性工程底座的“可观察证据”，机制层须补。",
    "从史学看，把复现性写成“可核的校验和”比写成“我们保证可复现”更诚实：校验和一致与否，一算便知。",
    "去特权构建还有安全含义：构建不依赖 root，减少了供应链攻击面，也让第三方能在沙箱里独立复现。",
    "与 15.6.2 的分工：15.6.2 记制品属性验收（时间戳、路径、工具链版本），本节记复现性的底座（构建环境与校验和）。",
    "与 15.6.1 的呼应：15.6.1 记可复现性成为系统属性，本节记支撑它的工程手段。",
    "限度：两条只说“无 root”与“校验和跨平台一致”，不含构建工具链的具体锁定方式与构建记录格式。",
    "另一条限度：“架构无关文件”限定了校验和一致的范围，架构相关文件是否也一致，两段未说。",
    "小结：复现性的可观察证据是无 root 构建（A）与跨平台校验和一致（B）；“工具链版本可锁”的机制须另证。",
    "“无 root 构建”听起来是小事，实则是复现性的门槛：需要 root 的构建无法在标准沙箱或 CI 里重跑，也就无从独立验证。",
    "把构建降到无特权，等于把“谁都能复现”从口号变成可操作：任何有普通账户的人都能跑一遍，比对校验和。",
    "校验和一致则是复现性的判决：同一源码、同一工具链版本，输出若一致，校验和相同；不一致则必有环境差异。",
    "这两条合起来，构成一套朴素的复现性协议：去特权构建（可重跑）＋校验和比对（可判决）。",
    "从工程学看，这套协议不依赖复杂工具，靠的是构建隔离与哈希；越简单越可靠，也越容易被采纳。",
    "限度再补一条：校验和一致只证明“字节相同”，不证明“构建过程无隐藏状态”；后者须靠构建记录与可复现构建工具。",
    "另需留意：无 root 构建也可能是容器化／沙箱化的副产物，其动机未必是复现性，也可能是安全；果与因须分清。",
    "对史学读者，复现性从“理念”落到“校验和一致”，正是技术史最看重的一步：可验证性替代了信任。",
    "至此，复现性底座的两条外在证据与限度都已交代；工具链锁定机制与构建记录格式留待构建文档补证。",
    "再补一层：复现性之所以成为“系统属性”而非附带好处，正是因为它要求构建、打包、发行各环节一致地遵守去特权与可校验两条纪律。",
    "缺任一环，校验和就会漂移：构建特权化则环境不一，打包不确定则字节不同，发行不签名则无从比对。",
    "因此复现性是系统工程，不是某个工具的开关；这也是它适合被写成“属性”而非“特性”的原因。",
    "本节到此为止。",
]

def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(ref, bid, cid, abstract, src):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-11 V36 补证批 b087）\n\n"
            + abstract + "引文出处：" + src + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第15章-FreeBSD 15.x：基本系统进入软件包时代（2025–2026）"


def write2(path, sub, sec, title, thesis, note, paras, qa, qb, blocks):
    fm = ("---\nstatus: filled\nvolume: 36\nchapter: 15\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-08\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = (fm + "# " + sub + " " + title + "\n\n"
         + "\n\n".join(paras) + "\n\n" + qlines(qa) + "\n\n" + qlines(qb) + "\n\n"
         + "\n".join(blocks) + "\n")
    if not s.endswith("\n\n"):
        s = s.rstrip("\n") + "\n\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))


blk1 = [block("3916", b16, "CL-RM-%d" % cmin, "15.0 公告：发行制品无 root 权限生成。", SRC1),
        block("3917", b17, "CL-RM-%d" % (cmin + 1), "15.0 注记：架构无关文件校验和各平台一致。", SRC2)]

write2(BASE + r"\15.6-构建与发行制品开始以可复现性为系统属性\15.6.3-复现性的工程底座.md",
       "15.6.3", "15.6", "复现性的工程底座",
       "复现性要求工具链版本可锁，前提由提交与构建记录提供。",
       "2026-12-11 g6-b087 以 15.0 公告/注记（ref 3916／3917，L3）填充；无 root 构建与校验和一致有据，工具链锁定机制须另证",
       P1, q1, q2, blk1)

c.close()
r.close()