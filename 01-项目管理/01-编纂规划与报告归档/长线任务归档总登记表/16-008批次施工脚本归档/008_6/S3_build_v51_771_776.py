# -*- coding: utf-8 -*-
"""008-6 g6-b097 · V51 7.7.1—7.7.6 T306 补证填充（代码美学定量研究）。

源：KOZBELT A, DEXTER S, DOLESE M, SEIDEL A. The aesthetics of software code:
A quantitative exploration[J]. Psychology of Aesthetics, Creativity, and the Arts,
2012, 6(1): 57-65. DOI 10.1037/a0025426（ref 11593，节选快照）。
块形：DOC_MINE ref11593#<blockid>，抬头“学术记载”（academic_work 映射），L2 纪律。
"""
import hashlib
import json
import os
import re
import subprocess

import duckdb

ROOT = r"D:\librebsd"
DBTOOL = ROOT + r"\00-编纂规则与格式规范\01-规则\脚本与命令\rust\target\release\dbtool.exe"
HC = ROOT + r"\04-现代研究文献\historical_claims.duckdb"
RT = ROOT + r"\04-现代研究文献\05-参考文献全文数据库\references_fulltext.duckdb"
HA = ROOT + r"\04-现代研究文献\historical_claims_audit.duckdb"
EXC = ROOT + r"\05-卷册大纲\映射\design\exceptions\V51.tsv"
SUP = ROOT + r"\05-卷册大纲\映射\design\supplement\V51.tsv"
B = ROOT + r"\05-卷册大纲\第51卷-DragonFly BSD 文化、社会与哲学（2003–2026）\第7章-美学：DragonFly BSD 的命名、符号与仪式\7.7-参照：美学史与软件美学研究"
TAG = "008-6-g6-b097"
SESSION = "DESKTOP-M5P610N:main-b097"
BATCH = "supp-V51-b097-008-6"
FLBATCH = "008-6-g6-b097-v51aes-20261212"
STAMP = "2026-12-12T17:00:00"
now = "2026-12-12 17:00:00"
SRC = "KOZBELT A, DEXTER S, DOLESE M, SEIDEL A. The aesthetics of software code: A quantitative exploration[J]. Psychology of Aesthetics, Creativity, and the Arts, 2012, 6(1): 57-65."
DISC = "引文按 L2 纪律：以上为背景性材料或学术二手，须与一手交叉验证，具体结论仍须回核原文与同期一手材料，不得单独引为定论。"


def run(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr


REUSE = os.environ.get("LOCK_IDS")
if REUSE:
    cmin, cmax = [int(x) for x in REUSE.split(",")]
    print("reuse lock", cmin, cmax)
else:
    rc, out, err = run([DBTOOL, "lock", "acquire", "--db", "historical_claims",
                        "--scope", "tag", "--tag", TAG, "--session", SESSION, "--count", "6"])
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
# ── raw_source 登记（幂等） ──
if c.execute("select count(*) from raw_source where source_id='SRC-ref:11593'").fetchone()[0] == 0:
    fp = ROOT + r"\04-现代研究文献\03-文献下载\06-html-snapshots\2012_Kozbelt_et_al_aesthetics_of_software_code.md"
    fh = hashlib.sha256(open(fp, "rb").read()).hexdigest()
    ft_txt = r.execute("select content from fulltext where reference_id='11593'").fetchone()[0]
    th = hashlib.sha256(ft_txt.encode()).hexdigest()
    c.execute("""insert into raw_source (source_id,namespace,source_db,source_table,local_pk,content_hash,
      title,source_type,carrier,source_layer,tier_basis,source_date,date_precision,author,
      first_hand,contemporary,retrospective,provenance_url,acquired_at,acquisition_method,
      legacy_status,created_at,updated_at,locator_kind,local_path,text_column,text_hash,revision,
      date_start,date_end,date_certainty,date_display)
      values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              ["SRC-ref:11593", "ref", "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb",
               "references", "11593", fh, "2012 Kozbelt et al aesthetics of software code",
               "academic_work", "journal_article", 2, "source_tier=primary;status=active", "2012", "year",
               "Kozbelt A, Dexter S, Dolese M, Seidel A", False, False, False,
               "https://doi.org/10.1037/a0025426", "2026-12-12", "web_fetch_official",
               "active", now, now, "db_fulltext",
               "04-现代研究文献/03-文献下载/06-html-snapshots/2012_Kozbelt_et_al_aesthetics_of_software_code.md",
               "content", th, 1, "2012-01-01", "2012-12-31", "unknown", "2012"])
    print("raw_source SRC-ref:11593 写入")

m = c.execute("select max(CAST(SUBSTR(evidence_id,8) AS INTEGER)) from evidence "
              "where regexp_matches(evidence_id,'^EV-SUP-[0-9]{6}$')").fetchone()[0]
evs = ["EV-SUP-%06d" % (m + i) for i in range(1, 7)]
for e in evs:
    assert c.execute("select count(*) from evidence where evidence_id=?", [e]).fetchone()[0] == 0, e
for i in range(6):
    cid = "CL-RM-%d" % (cmin + i)
    assert c.execute("select count(*) from claim where claim_id=?", [cid]).fetchone()[0] == 0, cid
print("EV", evs)


def blk(bid):
    row = r.execute("select id, block_content from fulltext_blocks where id=?", [bid]).fetchone()
    assert row is not None, bid
    return row[0], row[1]


def cut(t, a, b):
    i = t.index(a)
    j = t.index(b, i) + len(b)
    q = t[i:j]
    assert q in t and "\ufffd" not in q and "\u00ad" not in q
    return q


b01, t01 = blk("1686349")
b02, t02 = blk("1686370")
b03, t03 = blk("1686372")
b04, t04 = blk("1686368")
b05, t05 = blk("1686376")
b06, t06 = blk("1686374")

q1 = cut(t01, "As an initial exploration, we administered an online survey",
         "with trans-domain implications for aesthetics and creativity.")
q2 = cut(t02, "Specifically, each group indicated that judgments of ugly code",
         "for novices, Wilcoxon's z = -3.27, p = .001.")
q3 = cut(t03, "Participants rated the extent to which 62 aesthetic judgment criteria",
         "In each case, novices provided higher endorsements than experts.")
q4 = cut(t04, "Results also showed a main effect of functionality versus aesthetics",
         "for functionality and aesthetic considerations, respectively,")
q5 = cut(t05, "Naturally, as the first quantitative study of the topic of aesthetics",
         "some null results may have been observed due to limited power.")
q6 = cut(t06, "Our approach differs from the qualitative, descriptive accounts",
         "(e.g.. Lammers, 1986/2006; Oram & Wilson, 2007).")

EVS = [
    (evs[0], b01, q1, "论文以在线问卷测量 12 名专家与 38 名新手的代码审美体验，取频率、性质、时程与判据四项。", 0.9),
    (evs[1], b02, q2, "论文报告：丑的判断快于美的判断、美的判断快于正确的判断，两类样本的 Wilcoxon 检验均显著。", 0.9),
    (evs[2], b03, q3, "论文以 62 条判据测量，专家与新手的评分高度一致（r(60)=.84，p<.001）。", 0.9),
    (evs[3], b04, q4, "论文报告功能性的重要性显著高于审美考虑（F(1,44)=20.47，p<.001，η²=.317）。", 0.9),
    (evs[4], b05, q5, "论文自陈样本较小，部分零结果或受统计功效限制，须复现验证。", 0.9),
    (evs[5], b06, q6, "论文自陈其路径区别于此前以质性描述为主的写作（Lammers 1986/2006；Oram & Wilson 2007）。", 0.9),
]
CLS = [
    ("CL-RM-%d" % cmin,
     "2012 年发表的代码美学定量研究以在线问卷测量程序员审美体验，取频率、性质、时程与判据四项；样本为 12 名专家与 38 名新手。", evs[0]),
    ("CL-RM-%d" % (cmin + 1),
     "同研究报告“丑”的判断快于“美”的判断、“美”的判断又快于“正确”的判断（专家 z=-2.70／p=.007、新手 z=-4.20／p<.001；美快于正确 z=-2.21／p=.027、z=-3.27／p=.001）。", evs[1]),
    ("CL-RM-%d" % (cmin + 2),
     "同研究以 62 条判据测量，专家与新手对“美代码”判据的评分高度一致（r(60)=.84，p<.001），未呈系统分歧。", evs[2]),
    ("CL-RM-%d" % (cmin + 3),
     "同研究报告功能性的重要性评分显著高于审美考虑（F(1,44)=20.47，p<.001，η²=.317；均值 5.30 对 4.59）——美感被评为相当重要，但权重低于功能。", evs[3]),
    ("CL-RM-%d" % (cmin + 4),
     "同研究自陈样本较小，部分零结果或受统计功效限制；作为该题首个定量研究须复现验证——结论移用于内核代码尤须另标限定。", evs[4]),
    ("CL-RM-%d" % (cmin + 5),
     "同研究自陈其路径区别于此前以质性描述为主的写作（Lammers 1986/2006、Oram & Wilson 2007），后者构成本节参照的两种软件美学论述。", evs[5]),
]
for idx, (ev, bid, q, fact, conf) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, "SRC-ref:11593", "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2012-01-01", "year", conf, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L2", "引文逐字自公开刊物；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])


def block(bid, cid, summary):
    return ("<!-- DOC_MINE: ref11593#" + str(bid) + " -->\n"
            "**学术记载**（证据等级：L2，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-12 V51 美学参照补证批 b097）\n\n"
            + summary + "引文出处：" + SRC + "[2026-12-12].；" + DISC + "\n")


JOBS = [
    ("7.7.1", "代码美学的量化研究",
     "该研究以在线问卷测量程序员的审美体验，取频率、性质、时程与判据四项。",
     "2026-12-12 g6-b097 以 Kozbelt 等 2012 年论文（ref 11593，L2）填充；问卷四项与样本构成有据",
     [block(b01, "CL-RM-%d" % cmin,
            "论文摘要自陈：针对 12 名专家与 38 名新手实施在线问卷，测量其代码审美体验的频率、性质、时程与判据四项，并把定量路径标为对该题的首步探索。")],
     "SS-0011538", "V51.7.7.1", None),
    ("7.7.2", "美丑判断的反应时差异",
     "丑的判断最快，美的次之，正确与否最慢，三类判断在时程上分层。",
     "2026-12-12 g6-b097 以 Kozbelt 等 2012 年论文（ref 11593，L2）填充；两类样本的 Wilcoxon 检验数值有据",
     [block(b02, "CL-RM-%d" % (cmin + 1),
            "论文报告时程分层：丑的判断快于美的判断（专家 z=-2.70、p=.007；新手 z=-4.20、p<.001），美的判断又快于正确的判断（z=-2.21、p=.027；z=-3.27、p=.001）。")],
     "SS-0011539", "V51.7.7.2", None),
    ("7.7.3", "判据在专家与新手间的一致性",
     "专家与新手的审美判据高度相关，未呈系统分歧。",
     "2026-12-12 g6-b097 以 Kozbelt 等 2012 年论文（ref 11593，L2）填充；r(60)=.84 与少数分项差异有据",
     [block(b03, "CL-RM-%d" % (cmin + 2),
            "论文以 62 条判据测量，专家与新手评分高度一致（r(60)=.84，p<.001）；仅“短小／紧凑”等四项新手评分更高，整体未呈系统分歧。")],
     "SS-0011540", "V51.7.7.3", None),
    ("7.7.4", "美感与功能的权重比较",
     "美感被评为相当重要，但权重低于功能。",
     "2026-12-12 g6-b097 以 Kozbelt 等 2012 年论文（ref 11593，L2）填充；功能对美感的 ANOVA 主效应有据",
     [block(b04, "CL-RM-%d" % (cmin + 3),
            "论文报告功能性与审美比较的主效应显著（F(1,44)=20.47，p<.001，η²=.317，均值 5.30 对 4.59）：美感被评为相当重要，但权重低于功能。")],
     "SS-0011541", "V51.7.7.4", None),
    ("7.7.5", "样本规模对结论的限定",
     "该研究样本为 12 名专家与 38 名新手，结论移用于内核代码须另标限定。",
     "2026-12-12 g6-b097 以 Kozbelt 等 2012 年论文（ref 11593，L2）填充；作者自陈的样本与功效限度有据",
     [block(b05, "CL-RM-%d" % (cmin + 4),
            "论文自陈限度：样本较小，部分零结果或受统计功效限制；作为该题首个定量研究，结论须复现验证——移用于内核代码属跨域外推，须另标限定。")],
     "SS-0011542", "V51.7.7.5", None),
    ("7.7.6", "参照文献的三件构成",
     "本节参照由三件文献构成：代码美学定量研究，加两种软件美学论述。",
     "2026-12-12 g6-b097 以 Kozbelt 等 2012 年论文（ref 11593，L2）填充；其与 Lammers、Oram & Wilson 的对照关系有据",
     [block(b06, "CL-RM-%d" % (cmin + 5),
            "论文自陈其定量路径区别于此前以质性描述为主的写作——Lammers（1986/2006《Programmers at Work》）与 Oram & Wilson（2007《Beautiful Code》）两书即其标定的既有论述，与本研究的定量研究合成三件参照。")],
     "SS-0011543", "V51.7.7.6", None),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

made = 0
for sub, title, thesis, note, blocks, uid, key, _ in JOBS:
    path = B + "\\" + sub + "-" + title + ".md"
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: 7\nsection: 7.7\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + "\n".join(blocks) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", s)
    assert len(cids) == 1, (path, cids)
    a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                 values (?,?,?,?,?,?,?)""",
              [cids[0], uid, 1, True, "fill_link_v0_20261207", FLBATCH, STAMP])
    made += 1

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:11593", cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    label = key.split(".")[-1]
    topic = path[len("05-卷册大纲/"):].replace(".md", "")
    sup += "\t".join([key, "corpus_gap", "11593", cids[0], "academic_work", "secondary_authoritative", "D2",
                      "supp-V51-b097", "supplemented", "DOC_MINE ref11593#%s：%s" % (re.search(r"ref11593#(\d+)", blocks[0]).group(1), topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("b097 完成：6 节 filled、6 DOC_MINE 块、fill_link 6、exceptions 6、supplement 6")
c.close()
r.close()