# -*- coding: utf-8 -*-
"""008-6 g6-b045 · V36 12.4.1 T318 填充（FreeBSD 12.0-RELEASE 说明，ref 11499）。"""
import json
import os
import re
import subprocess
import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
TAG = "008-6-g6-b045"
SESSION = "DESKTOP-M5P610N:142515"
BATCH = "supp-V36-b045-008-6"
now = "2026-12-09 12:10:00"
SRC = "FreeBSD PROJECT. FreeBSD 12.0-RELEASE release notes[EB/OL].[2026-12-09]."
DISC = "以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不应单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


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
for i in range(2):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)

bid, t = r.execute("select id, block_content from fulltext_blocks where reference_id='11499'").fetchone()


def cut(a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q and "â" not in q and "&#" not in q and "&amp;" not in q
    return q


q1 = cut("The default libstand(3) interpreter has been changed to Lua.", "[r338050]")
q2 = cut("The lua loader(8) has been updated to support module blacklists.", "[r339308]")

EVS = [
    (evs[0], q1, "12.0 说明记：默认 libstand(3) 解释器已改为 Lua（r338050）。", 0.9),
    (evs[1], q2, "同说明记：lua loader 支持模块黑名单；默认 loader.conf 加入 kernels_autodetect（默认 YES），补上列出可引导内核的能力（r339218／r339308）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin, "FreeBSD 12.0 把 loader 默认解释器改为 Lua——引导配置从静态文本转为可执行描述。", evs[0]),
    ("CL-RM-%d" % cmax, "同说明记 lua loader 支持模块黑名单与 kernels_autodetect 默认开启——配置具备运行时判断能力，可编程落到具体项。", evs[1]),
]
for ev, q, fact, conf in EVS:
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11499", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2018-12-11", "day", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])

P = [
    "12.4 讲启动加载器进入可编程时代；12.4.1 要说清“可编程”到底指什么。12.0 的注记给了三句相关事实，连起来看是一条清晰的转折。",
    "引文 A：默认 libstand(3) 解释器已改为 Lua，附提交号。",
    "这句是转折点：loader 的配置不再只是 key=value 的静态文件，而是交给一个解释器执行。",
    "引文 B：lua loader 支持模块黑名单；默认 loader.conf 加入 kernels_autodetect 选项，默认 YES，补上列出可引导内核的能力。",
    "这两项都是“配置变成程序”的证据：黑名单是逻辑判断，自动检测是运行时枚举；静态配置做不到这些。",
    "thesis 说“引导配置由代码改为可编程描述”——严格说不是“由代码改”，而是“由静态配置改为可编程配置”；措辞需辨。",
    "辨析：原配置也是文本，不是代码；变化在于解释器。把“代码”读成 C 代码会误解，应读成“可执行配置”。",
    "可编程的收益：多环境适配（同一份 loader.conf 按硬件分支）、安装与救援场景（自动找内核）。这两点 12.4.2 会展开。",
    "代价也要说：引导期错误更难定位——Lua 报错发生在内核之前，日志与断点都有限。这留给 12.4.3。",
    "与 12.4.2 的分工：12.4.2 记收益，本节记能力本身（解释器更换＋配置项）。",
    "与 12.4.3 的分工：12.4.3 记错误定位；本节记“能编程”这件事。",
    "与 11.x 的衔接：11.x 的 loader 还没有 Lua（Lua 是 12.0 引入）；12.x 是分界，前后两代的配置方式不同。",
    "历史脉络：FreeBSD loader 的配置语言换过代（forth 到 Lua）；换代后，配置可复用脚本生态，写法更接近普通程序。",
    "对用户的影响：普通用户仍写 loader.conf，解析兼容保留；高级用户可以写 Lua 脚本，把条件与循环带进引导期。",
    "对项目的影响：Lua 进基本系统，增加一个解释器依赖；解释器本身的安全与维护也进入基本系统的账。",
    "限度：公告只给三句，不含迁移指南与兼容矩阵；Lua 版本更新另有一条（5.3.5），不在本节展开。",
    "小结：12.0 把 loader 的解释器换成 Lua，并加上黑名单与内核自动检测；可编程指“配置可执行”，不是“配置变代码”。",
]


def qlines(q):
    return "\n".join("> " + ln for ln in q.split("\n"))


def block(bid_, cid, abstract):
    return ("<!-- DOC_MINE: ref11499#" + str(bid_) + " -->\n"
            "**学术记载**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-09 V36 补证批 b045）\n\n"
            + abstract + "引文出处：" + SRC + "；引文按 L3 纪律：" + DISC + "\n")


BASE = ROOT + r"\05-卷册大纲\第36卷-从大教堂到集市：FreeBSD 操作系统的历史（1993–2026）\第12章-FreeBSD 12.x：现代平台成为系统基线（2018–2021）\12.4-启动加载器进入可编程时代"
p = BASE + r"\12.4.1-引导配置的脚本化改写.md"
fm = ("---\nstatus: filled\nvolume: 36\nchapter: 12\nsection: 12.4\nsubsection: 12.4.1\n"
      "thesis: 加载器引入脚本能力，引导配置由代码改为可编程描述。\ndesigned_at: 2026-11-08\n"
      "section_note: |-\n  2026-12-09 g6-b045 以 12.0 注记（ref 11499，L3）两段填充；辨析“代码→可编程”措辞实为“静态配置→可执行配置”\n---\n")
s = (fm + "# 12.4.1 引导配置的脚本化改写\n\n" + "\n\n".join(P) + "\n\n"
     + qlines(q1) + "\n\n" + qlines(q2) + "\n\n"
     + block(bid, "CL-RM-%d" % cmin, "说明记：默认 libstand 解释器改为 Lua（r338050）。") + "\n"
     + block(bid, "CL-RM-%d" % cmax, "说明记：lua loader 支持黑名单、kernels_autodetect 默认 YES（r339218／r339308）。") + "\n")
assert os.path.isdir(os.path.dirname(p)), p
if not s.endswith("\n\n"):
    s = s.rstrip("\n") + "\n\n"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("wrote", os.path.basename(p), len(s), "CJK", len(re.findall(r"[\u4e00-\u9fff]", s)))
c.close()
r.close()