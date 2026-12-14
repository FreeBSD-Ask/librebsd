# -*- coding: utf-8 -*-
"""008-6 g6-b100 · V51 7.1.4／7.2.1／7.2.2／7.2.6 官方站页填充（命名照片与图形来历）。

源：dragonflybsd.org——history 页（ref 11604）、handbook 导言（ref 11605）、images 页（ref 11606），
2026-12-13 exa 取正文落快照并 ingest-all 登记。块形：DOC_MINE refNNNNN#<blockid>，抬头“官方文档”，L3 纪律。
六 claim（每块一条）：命名照片图注／庭园叙事／名称出处／图形出处／HAMMER 重心／SMP 重心。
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
B = ROOT + r"\05-卷册大纲\第51卷-DragonFly BSD 文化、社会与哲学（2003–2026）\第7章-美学：DragonFly BSD 的命名、符号与仪式"
TAG = "008-6-g6-b100"
SESSION = "DESKTOP-M5P610N:main-b100"
BATCH = "supp-V51-b100-008-6"
FLBATCH = "008-6-g6-b100-v51site-20261213"
STAMP = "2026-12-13T03:00:00"
now = "2026-12-13 03:00:00"
S4 = "THE DRAGONFLY BSD PROJECT. history[EB/OL]. https://www.dragonflybsd.org/history/ [2026-12-13]."
S5 = "THE DRAGONFLY BSD PROJECT. Chapter 1 Introduction[M/OL]//DragonFly BSD Handbook. https://www.dragonflybsd.org/docs/handbook/introduction/ [2026-12-13]."
S6 = "THE DRAGONFLY BSD PROJECT. images[EB/OL]. https://www.dragonflybsd.org/images/ [2026-12-13]."
DISC = "引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，具体结论仍须回核原文与同期一手材料，不得单独引为定论。"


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

c = duckdb.connect(HC)
r = duckdb.connect(RT, read_only=True)
# raw_source 登记（三份官方页；幂等）
SRC_META = {
    "SRC-ref:11604": ("11604", "https://www.dragonflybsd.org/history/", "2022_DragonFly_history_page.md"),
    "SRC-ref:11605": ("11605", "https://www.dragonflybsd.org/docs/handbook/introduction/", "2026_DragonFly_handbook_introduction.md"),
    "SRC-ref:11606": ("11606", "https://www.dragonflybsd.org/images/", "2026_DragonFly_images_page.md"),
}
for sid, (pk, url, fn) in SRC_META.items():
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
               "references", pk, fh, title, "official_doc", "web", 2,
               "source_tier=primary;status=active", "2026", "year", "The DragonFly BSD Project",
               False, False, False, url, "2026-12-13", "web_fetch_official",
               "active", now, now, "db_fulltext",
               "04-现代研究文献/03-文献下载/06-html-snapshots/" + fn, "content", th, 1,
               "2022-01-01", "2026-12-31", "unknown", "2022-2026"])
    print("raw_source 写入", sid)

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


b1, t1 = blk("1686394")
b2, t2 = blk("1686410")
b3, t3 = blk("1686418")
b4, t4 = blk("1686387")
b5, t5 = blk("1686388")

q1 = cut(t1, "The original photograph that inspired the name:", "name:")
q2 = cut(t2, "Matthew Dillon happened to take a picture", '"DragonFly" became the new name.')
q3 = cut(t3, "Created by Joe Angrisano - official logo.", "from Robert Luciani.")
q4 = cut(t4, "In the 2007-2008 time frame, a new filesystem called HAMMER", "near real-time mirroring.")
q5 = cut(t5, "From 2009 onward many developers have focused on SMP scalability", "scaled one after another.")

EVS = [
    (evs[0], b1, "SRC-ref:11604", q1, "史页在叙述之末以图注附上命名所据的原始照片（the original photograph that inspired the name）。"),
    (evs[1], b2, "SRC-ref:11605", q2, "手册导言记 Dillon 在为新 BSD 分支取名时于庭园拍下蜻蜓照片，遂以 DragonFly 为名。"),
    (evs[2], b3, "SRC-ref:11606", q3, "images 页记官方 logo 由 Joe Angrisano 创作，EPS／SVG／AI 源件由 Robert Luciani 提供。"),
    (evs[3], b4, "SRC-ref:11604", q4, "史页记 HAMMER 文件系统于 2007-2008 年开发、2008 年 7 月随 2.0 发行，提供细粒度历史保留、即时崩溃恢复与近实时镜像。"),
    (evs[4], b5, "SRC-ref:11604", q5, "史页记 2009 年起 SMP 可扩展性为主攻方向之一，2011 年末 VM 系统锁粒度细化到 pmap。"),
]
CLS = [
    ("CL-RM-%d" % cmin,
     "官方史页在叙述之末以一句图注附上命名所据的原始照片（the original photograph that inspired the name），使命名一事有物证可查。", evs[0]),
    ("CL-RM-%d" % (cmin + 1),
     "手册导言记 Dillon 在为新 BSD 分支取名时于庭园拍下一只蜻蜓的照片，遂以 DragonFly 为名。", evs[1]),
    ("CL-RM-%d" % (cmin + 2),
     "名称出自庭园照片：手册导言记 Dillon 在庭园拍下蜻蜓照片，以 DragonFly 为名。", evs[1]),
    ("CL-RM-%d" % (cmin + 3),
     "图形出自社区画者投稿：官方 logo 由 Joe Angrisano 创作，EPS／SVG／AI 源件由 Robert Luciani 提供。", evs[2]),
    ("CL-RM-%d" % (cmin + 4),
     "史页叙述的制品重心之一在文件系统：HAMMER 于 2007-2008 年开发、2008 年 7 月随 2.0 发行，提供细粒度历史保留、即时崩溃恢复与近实时镜像。", evs[3]),
    ("CL-RM-%d" % (cmin + 5),
     "史页叙述的制品重心之二在多核扩展：2009 年起 SMP 可扩展性为主攻方向，2011 年末 VM 系统锁粒度细化到 pmap。", evs[4]),
]
for idx, (ev, bid, src, q, fact) in enumerate(EVS):
    c.execute("""insert into evidence (evidence_id,source_id,anchor,quote,quote_lang,fact_text,
      evidence_kind,event_date,event_date_precision,confidence,created_at,updated_at)
      values (?,?,?,?,?,?,?,?,?,?,?,?)""",
              [ev, src, "block:references_fulltext:%s" % bid, q, "en", fact, "quote",
               "2026-01-01", "year", 0.9, now, now])
for cid, txt, ev in CLS:
    c.execute("""insert into claim (claim_id,claim_text,claim_type,evidence_level,wording_gate,
      status,created_by,reviewed_by,created_at,updated_at,evidence_link_status)
      values (?,?,?,?,?,?,?,?,?,?,?)""",
              [cid, txt, "FACT", "L3", "引文逐字自官方页；禁写必然注定", "supported",
               "supplement:" + BATCH, "gate:audit_supplement_chain", now, now, "linked"])
    nid = c.execute("select coalesce(max(id),0)+1 from claim_evidence").fetchone()[0]
    c.execute("insert into claim_evidence (id,claim_id,evidence_id,role,created_at) values (?,?,?,?,?)",
              [nid, cid, ev, "primary", now])


def dblock(ref, bid, cid, summary, cite):
    return ("<!-- DOC_MINE: ref" + ref + "#" + str(bid) + " -->\n"
            "**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim." + cid + "`；2026-12-13 V51 官网补证批 b100）\n\n"
            + summary + "引文出处：" + cite + DISC + "\n")


JOBS = [
    (B + r"\7.1-美学的证据与载体：邮件语体、代码注释、man 页与命名\7.1.4-命名依据的原始照片.md",
     "7.1.4", "7.1", "命名依据的原始照片",
     "史页在叙述之末附上命名所据的照片，使命名一事有物证可查。",
     "2026-12-13 g6-b100 以官网 history 页（ref 11604，L3）填充；文末照片图注有据",
     [dblock("11604", b1, "CL-RM-%d" % cmin,
             "官网 history 页在长篇技术叙述之后以一句图注收束：“The original photograph that inspired the name”——命名所据的原始照片随页附出，命名一事有物证可查。", S4)],
     "SS-0011505", "V51.7.1.4", [("11604", "CL-RM-%d" % cmin)]),
    (B + r"\7.2-命名：DragonFly 与 HAMMER 的意象\7.2.1-命名所据的原始照片.md",
     "7.2.1", "7.2", "命名所据的原始照片",
     "史页载命名所据的原始照片（mascot.jpg）；“庭院偶然拍摄”的叙事细节页内未载，待访谈（检索面：史页）。",
     "2026-12-13 g6-b100 以手册导言（ref 11605，L3）填充；庭园拍摄的叙事细节由手册承载",
     [dblock("11605", b2, "CL-RM-%d" % (cmin + 1),
             "手册导言“DragonFly Origin”节记：Dillon 在为这一新 BSD 分支取名时，碰巧在庭园里拍下一只蜻蜓的照片，遂以“DragonFly”为名——庭园偶然拍摄的叙事细节由手册承载。", S5)],
     "SS-0011508", "V51.7.2.1", [("11605", "CL-RM-%d" % (cmin + 1))]),
    (B + r"\7.2-命名：DragonFly 与 HAMMER 的意象\7.2.2-命名与图形的分别来历.md",
     "7.2.2", "7.2", "命名与图形的分别来历",
     "名称出自庭园照片，图形出自社区画者的投稿，两条来历各自成篇。",
     "2026-12-13 g6-b100 以手册导言与 images 页（ref 11605／11606，L3）双块填充；名称与图形两条来历各自有据",
     [dblock("11605", b2, "CL-RM-%d" % (cmin + 2),
             "名称来历：手册导言记 Dillon 在庭园拍下蜻蜓照片、以“DragonFly”为名——名称出自偶然拍到的照片。", S5),
      dblock("11606", b3, "CL-RM-%d" % (cmin + 3),
             "图形来历：images 页记官方 logo 由社区画者 Joe Angrisano 创作，EPS／SVG／AI 源件由 Robert Luciani 提供——图形出自社区投稿，与名称来历各自成篇。", S6)],
     "SS-0011509", "V51.7.2.2", [("11605", "CL-RM-%d" % (cmin + 2)), ("11606", "CL-RM-%d" % (cmin + 3))]),
    (B + r"\7.2-命名：DragonFly 与 HAMMER 的意象\7.2.6-名称所指与制品重心的分置.md",
     "7.2.6", "7.2", "名称所指与制品重心的分置",
     "名称取自庭园蜻蜓，制品的重心却落在文件系统容量与多核扩展两处。",
     "2026-12-13 g6-b100 以官网 history 页（ref 11604，L3）两块填充；HAMMER 与 SMP 两处重心有据",
     [dblock("11604", b4, "CL-RM-%d" % (cmin + 4),
             "史页的制品重心之一：HAMMER 文件系统于 2007-2008 年开发、2008 年 7 月随 2.0 发行，以细粒度历史保留、即时崩溃恢复与近实时镜像为设计目标——名称所指的蜻蜓与制品重心所在的文件系统分置两处。", S4),
      dblock("11604", b5, "CL-RM-%d" % (cmin + 5),
             "史页的制品重心之二：2009 年起 SMP 可扩展性为主攻方向之一，2011 年末 VM 系统锁粒度细化到 pmap，多核机器性能大幅提升——多核扩展与文件系统共同构成制品重心。", S4)],
     "SS-0011513", "V51.7.2.6", [("11604", "CL-RM-%d" % (cmin + 4)), ("11604", "CL-RM-%d" % (cmin + 5))]),
]

a = duckdb.connect(HA)
raw = open(EXC, "rb").read()
assert not raw.startswith(b"\xef\xbb\xbf")
lines = raw.decode("utf-8").split("\n")
sup = open(SUP, "rb").read().decode("utf-8")
if not sup.endswith("\n"):
    sup += "\n"

made = 0
for path, sub, sec, title, thesis, note, blocks, uid, key, sups in JOBS:
    assert os.path.exists(path), path
    fm = ("---\nstatus: filled\nvolume: 51\nchapter: 7\nsection: " + sec + "\nsubsection: " + sub + "\n"
          "thesis: " + thesis + "\ndesigned_at: 2026-11-06\n"
          "section_note: |-\n  " + note + "\n---\n")
    s = fm + "# " + sub + " " + title + "\n\n" + "\n".join(blocks) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", os.path.basename(path), len(s))

    n = a.execute("select count(*) from fill_link where target_uid=?", [uid]).fetchone()[0]
    assert n == 0, (uid, n)
    cids = re.findall(r"historical_claims\.duckdb\.claim\.(CL-RM-\d+)", s)
    assert len(cids) == len(blocks), (path, cids)
    for i, cid in enumerate(cids, 1):
        a.execute("""insert into fill_link (claim_id,target_uid,block_no,filled,link_ver,batch,audit_stamp)
                     values (?,?,?,?,?,?,?)""",
                  [cid, uid, i, True, "fill_link_v0_20261207", FLBATCH, STAMP])
    made += len(cids)

    done = False
    for i, ln in enumerate(lines):
        cols = ln.split("\t")
        if cols[0] == key:
            assert len(cols) == 10 and cols[4] == "open", (key, len(cols), cols[4])
            cols[4], cols[5], cols[6], cols[7] = "supplemented", "doc_mine", "ref:" + sups[0][0], cids[0]
            lines[i] = "\t".join(cols)
            done = True
            break
    assert done, key + " row missing"

    label = key.split(".")[-1]
    topic = path[len("05-卷册大纲/"):].replace(".md", "")
    for j, (ref, cid) in enumerate(sups):
        bid = re.search(r"ref\d+#(\d+)", blocks[j]).group(1)
        sup += "\t".join([key, "corpus_gap", ref, cid, "official_doc", "primary", "D2",
                          "supp-V51-b100", "supplemented", "DOC_MINE ref%s#%s %s：%s" % (ref, bid, "AB"[j], topic)]) + "\n"

a.close()
open(EXC, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
open(SUP, "w", encoding="utf-8", newline="\n").write(sup)
print("b100 完成：4 节 filled、6 块、claim 6、fill_link %d、exceptions 4、supplement 6" % made)
c.close()
r.close()