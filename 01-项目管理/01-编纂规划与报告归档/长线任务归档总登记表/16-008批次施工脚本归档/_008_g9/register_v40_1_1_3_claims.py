# -*- coding: utf-8 -*-
"""008-9 T306/T307：V40.1.1.3 claim 登记（动态取号＋事务内断言）。

references 已于前批写入（按 source_url 定位）。本脚本在 historical_claims 内一事务写
raw_source→evidence→claim→claim_evidence，claim_id 取事务内 max+1 并断言唯一，
以应对多会话撞号竞态（水位锁不总被遵守，2026-12-09 实测）。
"""
import datetime
import duckdb

HC = "04-现代研究文献/historical_claims.duckdb"
FT = "04-现代研究文献/05-参考文献全文数据库/references_fulltext.duckdb"
NOW = datetime.datetime.now().isoformat(timespec="seconds")
CITE = "008-9"

URLS = [
    "https://minnie.tuhs.org/BSD-info/1993-announce.html",
    "https://www.krsaborio.net/bsd/research/1992/0719.htm",
    "https://github.com/386bsd/386bsd/blob/2.0/CONTRIB.TXT",
    "https://minnie.tuhs.org/94Web/BSD-info/FAQs/genfaq0.txt",
    "https://docs-archive.freebsd.org/doc/3.2-RELEASE/usr/share/doc/handbook/handbook291.html",
]
META = [
    ("web_archive", "web", 3, False, False, "1993", "Toomey W", "TUHS",
     "22 Jun 1993 - [ANNOUNCE] Patchkit 0.2.4", "en", "1993-06-22", 0.85),
    ("mail_usenet", "email", 1, True, True, "1992", "Jolitz W F", "386BSD Project",
     "patch system have been created (see the ROADMAP file).", "en", "1992-07-19", 0.95),
    ("official_doc", "doc_official", 1, True, True, "1994", "386BSD Project", "386BSD Project",
     "Unofficial FAQs, Patchkits and Bug Lists for Release 0.1:", "en", "1994-08-05", 0.9),
    ("newsgroup-post", "email", 2, True, True, "1993", "Burgess D", "UNIX user community",
     "There is an 'unofficial' patchkit which is available from many anonymous FTP sources", "en", "1993-12-27", 0.85),
    ("official_doc", "web", 3, False, False, "2000", "FreeBSD Project", "FreeBSD Project",
     "386BSD Patch Kit Patch Contributors", "en", "2000", 0.7),
]

CLAIM_TEXT = ("386BSD 0.1 的社区补丁以非官方 patchkit 形式积累：Jolitz 的 0.1 公告明言官方与非官方两套补丁体系"
              "（指向 ROADMAP）；386bsd 邮件列表 FAQ 称非官方 patchkit 可自多个匿名 FTP 源取得；FreeBSD 文档存档列"
              "386BSD Patch Kit 补丁贡献者名录；386BSD 1.0 的 CONTRIB.TXT 记非官方 FAQ、patchkit 与 bug 清单由"
              "Jordan Hubbard、Terry Lambert、Nate Williams 维护。")


def ref_ids():
    con = duckdb.connect(FT, read_only=True)
    ids = []
    for u in URLS:
        rows = con.execute("SELECT id FROM reference WHERE source_url=?", [u]).fetchall()
        assert len(rows) == 1, (u, rows)
        ids.append(rows[0][0])
    con.close()
    return ids


def main():
    rids = ref_ids()
    print("ref ids", rids)
    con = duckdb.connect(HC)
    try:
        con.execute("BEGIN TRANSACTION")
        mx = int(con.execute("SELECT max(CAST(SUBSTR(claim_id,7) AS INTEGER)) FROM claim WHERE claim_id LIKE 'CL-RM-%'").fetchone()[0])
        cid = f"CL-RM-{mx+1:06d}"
        assert con.execute("SELECT count(*) FROM claim WHERE claim_id=?", [cid]).fetchone()[0] == 0
        evmax = int(con.execute("SELECT max(CAST(SUBSTR(evidence_id,7) AS INTEGER)) FROM evidence WHERE evidence_id LIKE 'EV-DB-%'").fetchone()[0])
        ev_ids = []
        for i, ((rid, m)) in enumerate(zip(rids, META)):
            stype, carrier, layer, fh, cont, sdate, author, org, quote, lang, edate, conf = m
            src = f"SRC-ref:{rid}"
            assert con.execute("SELECT count(*) FROM raw_source WHERE source_id=?", [src]).fetchone()[0] == 0, src
            con.execute(
                "INSERT INTO raw_source (source_id, namespace, source_table, local_pk, title, source_type, carrier, "
                "source_layer, source_date, date_precision, author, organization, first_hand, contemporary, "
                "provenance_url, acquired_at, created_at, updated_at) "
                "VALUES (?, 'ref', 'references', ?, ?, ?, ?, ?, ?, 'year', ?, ?, ?, ?, ?, ?, ?, ?)",
                [src, rid, URLS[i], stype, carrier, layer, sdate, author, org, fh, cont, URLS[i], NOW, NOW, NOW])
            ev = f"EV-DB-{evmax+1+i:06d}"
            assert con.execute("SELECT count(*) FROM evidence WHERE evidence_id=?", [ev]).fetchone()[0] == 0
            con.execute(
                "INSERT INTO evidence (evidence_id, source_id, anchor, quote, quote_lang, evidence_kind, event_date, "
                "confidence, extracted_by, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, 'quote', ?, ?, '008-9', ?, ?)",
                [ev, src, f"ref{rid}#web", quote, lang, edate, conf, NOW, NOW])
            ev_ids.append(ev)
        con.execute(
            "INSERT INTO claim (claim_id, claim_text, evidence_level, wording_gate, status, created_by, created_at, updated_at) "
            "VALUES (?, ?, 'L3', '多处同时代文档相互印证（官方公告、FAQ、贡献者名录）', 'supported', ?, ?, ?)",
            [cid, CLAIM_TEXT, CITE, NOW, NOW])
        for ev in ev_ids:
            con.execute("INSERT INTO claim_evidence (claim_id, evidence_id, role, created_at) VALUES (?, ?, 'primary', ?)",
                        [cid, ev, NOW])
        con.execute("COMMIT")
        print("WROTE", cid, ev_ids)
    except Exception:
        con.execute("ROLLBACK")
        raise
    finally:
        con.close()
    con = duckdb.connect(HC, read_only=True)
    n, d = con.execute("SELECT count(*), count(DISTINCT claim_id) FROM claim WHERE claim_id=?", [cid]).fetchone()
    e = con.execute("SELECT count(*) FROM claim_evidence WHERE claim_id=?", [cid]).fetchone()[0]
    con.close()
    assert n == d == 1 and e == 5, (n, d, e)
    print("verified", cid, "links", e)


if __name__ == "__main__":
    main()
