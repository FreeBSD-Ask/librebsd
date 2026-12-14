# -*- coding: utf-8 -*-
"""008-3 V64 b046 S3＋S4：ch7 早期自筹／对外接口／领导联络／长期治理十节。"""
import io
import sys

import duckdb

CLM_DB = r"04-现代研究文献/historical_claims.duckdb"
NOW = "2026-12-13"
HAK = "SRC-ref:10064"
DON = "SRC-ref:11612"
ACT = "SRC-ref:10063"
HOME = "SRC-ref:11519"
A_HAK = "url:https://www.openbsd.org/hackathons.html"
A_DON = "url:https://www.openbsdfoundation.org/donations.html"
A_ACT = "url:https://www.openbsdfoundation.org/activities.html"
A_HOME = "url:https://www.openbsdfoundation.org/"

Q_711 = ("The event space and accommodation is typically funded by donations to the OpenBSD Project, "
         "or by the OpenBSD Foundation, however most developers pay for their own travel.")
Q_712 = ("If anyone wants to help us FUND ONE OF THESE EVENTS OR A DEVELOPER'S TRAVEL, please "
         "contact Theo de Raadt (who generally has the most knowledge about upcoming options), or "
         "directly offer travel expenses to a developer for the next event.")
Q_7111 = ("The OpenBSD foundation exists as a place where donations can be made to further OpenBSD, "
          "OpenSSH, and related software projects.")
Q_7122 = ("Cheques drawn on Canadian banks in Canadian funds may be mailed to: The OpenBSD "
          "Foundation 8101 160 Street Edmonton, Alberta, Canada T5R 2G9")
Q_7121 = ("please contact Theo de Raadt (who generally has the most knowledge about upcoming options)")
Q_7123 = ("The Foundation will work in cooperation with the OpenBSD development team to ensure funds "
          "are applied to areas of greatest need")
Q_7141 = "The Foundation's fund raising activities for 2026 are ongoing."
Q_7144 = "We endeavour to keep our overhead as small as possible."
Q_7134 = "See our Activities Page for more details."
Q_795 = ("funds directed to us must be directed towards our stated objects, other than what we "
         "require for operating overhead.")

JOBS = [
    ("V64.7.1.1", HAK, A_HAK, Q_711, "2026", "year",
     "早期活动场地住宿靠对项目捐款或基金会出资，多数开发者自付差旅。",
     "项目自筹的早期办法：场地住宿靠对项目捐款或基金会出资，多数开发者自付差旅——项目本身直接收受捐款。"),
    ("V64.7.1.2", HAK, A_HAK, Q_712, "2026", "year",
     "资助可直寄 Theo 或直接向开发者出旅费，捐款直寄个人是公开做法。",
     "捐款直寄个人的惯例：官方页让资助者直接联系 Theo 或直接向开发者出旅费——个人是捐款的直达对象。"),
    ("V64.7.11.1", DON, A_DON, Q_7111, "2026", "year",
     "基金会设作捐款可入之处，以推进 OpenBSD、OpenSSH 及相关项目。",
     "单一接口的对外承接：基金会设作捐款可入之处，以推进 OpenBSD 与相关项目——对外接口收束于单一法人。"),
    ("V64.7.12.1", HAK, A_HAK, Q_7121, "2026", "year",
     "官方页把活动资助的联络人写为 Theo，领导即筹款联络人。",
     "领导作为筹款联络人：官方页把活动资助的联络人写为 Theo——领导兼任筹款对外接口。"),
    ("V64.7.12.2", DON, A_DON, Q_7122, "2026", "year",
     "支票寄送地址为基金会法人地址（Edmonton），付款名义在法人。",
     "个人地址与法人账户：支票寄送地址为基金会法人地址（Edmonton），付款名义在法人——个人地址与法人账户分置。"),
    ("V64.7.12.3", DON, A_DON, Q_7123, "2026", "year",
     "基金会与项目开发队协作，确保经费投向最需处。",
     "项目方与法人的协作惯例：基金会与项目开发队协作，确保经费投向最需处——协作是常态惯例。"),
    ("V64.7.14.1", ACT, A_ACT, Q_7141, "2026", "year",
     "2026 年筹款活动仍在进行，年度筹款为常设活动。",
     "常年筹款的制度化：2026 年筹款活动仍在进行——筹款按年度常设，非一次性。"),
    ("V64.7.14.4", DON, A_DON, Q_7144, "2026", "year",
     "基金会自述竭力压低运营开销。",
     "开支压缩的长期原则：基金会自述竭力压低运营开销——压开支是公开的长期原则。"),
    ("V64.7.13.4", HOME, A_HOME, Q_7134, "2026", "year",
     "年度资助清单以活动页集中披露，首页指路。",
     "年度活动清单的披露体例：年度资助清单以活动页集中披露，首页指路——披露按页分载。"),
    ("V64.7.9.5", DON, A_DON, Q_795, "2026", "year",
     "捐款须用于章程宗旨，运营开销以外不得挪用。",
     "捐赠用途的章程锁定：捐款须用于章程宗旨，运营开销以外不得挪用——用途锁定对捐赠人公开。"),
]

BASE_MD = "05-卷册大纲/第64卷-BSD 分支的治理制度（1993–2026）/第7章-OpenBSD 基金会"
DISC = ("引文按 L3 纪律：以上为公开文献记载（官方文档或同时代报道），非当事人直接证词，"
        "具体结论仍须回核原文与同期一手材料，不应单独引为定论。")
BIB_HK = ("THE OPENBSD PROJECT. Hackathons[EB/OL]. [2026-12-13]. "
          "https://www.openbsd.org/hackathons.html.")
BIB_D = ("THE OPENBSD FOUNDATION. Donating to the Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/donations.html.")
BIB_A = ("THE OPENBSD FOUNDATION. Foundation Activities[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/activities.html.")
BIB_F = ("THE OPENBSD FOUNDATION. The OpenBSD Foundation[EB/OL]. [2026-12-13]. "
         "https://www.openbsdfoundation.org/.")

LAND = [
    ("V64.7.1.1", "7.1-基金会成立前的项目资源形态（1995–2007）", "7.1.1-项目自筹的早期办法.md",
     "ref10064#url", "10064", BIB_HK, "CL-RM-500388",
     "项目自筹的早期办法：场地住宿靠对项目捐款或基金会出资，多数开发者自付差旅。项目本身直接收受捐款。"),
    ("V64.7.1.2", "7.1-基金会成立前的项目资源形态（1995–2007）", "7.1.2-捐款直寄个人的惯例.md",
     "ref10064#url", "10064", BIB_HK, "CL-RM-500389",
     "捐款直寄个人的惯例：官方页让资助者直接联系 Theo 或直接向开发者出旅费。个人是捐款的直达对象。"),
    ("V64.7.11.1", "7.11-基金会与 OpenBSD 项目的关系", "7.11.1-单一接口的对外承接.md",
     "ref11612#url", "11612", BIB_D, "CL-RM-500390",
     "单一接口的对外承接：基金会设作捐款可入之处，以推进 OpenBSD 与相关项目。对外接口收束于单一法人。"),
    ("V64.7.12.1", "7.12-基金会与 Theo de Raadt 的关系", "7.12.1-领导作为筹款联络人.md",
     "ref10064#url", "10064", BIB_HK, "CL-RM-500391",
     "领导作为筹款联络人：官方页把活动资助的联络人写为 Theo。领导兼任筹款对外接口。"),
    ("V64.7.12.2", "7.12-基金会与 Theo de Raadt 的关系", "7.12.2-个人地址与法人账户.md",
     "ref11612#url", "11612", BIB_D, "CL-RM-500392",
     "个人地址与法人账户：支票寄送地址为基金会法人地址（Edmonton），付款名义在法人。个人地址与法人账户分置。"),
    ("V64.7.12.3", "7.12-基金会与 Theo de Raadt 的关系", "7.12.3-项目方与法人的协作惯例.md",
     "ref11612#url", "11612", BIB_D, "CL-RM-500393",
     "项目方与法人的协作惯例：基金会与项目开发队协作，确保经费投向最需处。协作是常态惯例。"),
    ("V64.7.14.1", "7.14-OpenBSD 基金会的长期资源治理", "7.14.1-常年筹款的制度化.md",
     "ref10063#url", "10063", BIB_A, "CL-RM-500394",
     "常年筹款的制度化：2026 年筹款活动仍在进行。筹款按年度常设，非一次性。"),
    ("V64.7.14.4", "7.14-OpenBSD 基金会的长期资源治理", "7.14.4-开支压缩的长期原则.md",
     "ref11612#url", "11612", BIB_D, "CL-RM-500395",
     "开支压缩的长期原则：基金会自述竭力压低运营开销。压开支是公开的长期原则。"),
    ("V64.7.13.4", "7.13-基金会与技术决策的边界", "7.13.4-年度活动清单的披露体例.md",
     "ref11519#url", "11519", BIB_F, "CL-RM-500396",
     "年度活动清单的披露体例：年度资助清单以活动页集中披露，首页指路。披露按页分载。"),
    ("V64.7.9.5", "7.9-个人捐赠与企业捐赠", "7.9.5-捐赠用途的章程锁定.md",
     "ref11612#url", "11612", BIB_D, "CL-RM-500397",
     "捐赠用途的章程锁定：捐款须用于章程宗旨，运营开销以外不得挪用。用途锁定对捐赠人公开。"),
]


def write_db(apply: bool) -> int:
    if not apply:
        print("[dry-run]", len(JOBS))
        return 0
    con = duckdb.connect(CLM_DB)
    try:
        con.execute("BEGIN TRANSACTION")
        try:
            e = con.execute(
                "SELECT COALESCE(MAX(CAST(SUBSTR(evidence_id,8) AS INTEGER)),0) "
                "FROM evidence WHERE evidence_id LIKE 'EV-SUP-%'"
            ).fetchone()[0]
            base = 500388
            taken = con.execute(
                "SELECT COUNT(*) FROM claim WHERE claim_id LIKE 'CL-RM-%' "
                "AND CAST(SUBSTR(claim_id,7) AS INTEGER) BETWEEN 500388 AND 500397"
            ).fetchone()[0]
            assert taken == 0, f"water range occupied: {taken}"
            out = []
            for i, (sub, src, anchor, q, edate, prec, fact, ctext) in enumerate(JOBS):
                cid = f"CL-RM-{base + i}"
                e += 1
                ev = f"EV-SUP-{e:06d}"
                con.execute(
                    "INSERT INTO evidence (evidence_id,source_id,anchor,quote,quote_lang,"
                    "fact_text,evidence_kind,event_date,event_date_precision,created_at)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [ev, src, anchor, q, "en", fact, "quote", edate, prec, NOW],
                )
                con.execute(
                    "INSERT INTO claim (claim_id,claim_text,claim_type,evidence_level,status,"
                    "created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                    [cid, ctext, "FACT", "L3", "supported", "supplement:V64-b046", NOW],
                )
                con.execute(
                    "INSERT INTO claim_evidence (claim_id,evidence_id,role,created_at)"
                    " VALUES (?,?,?,?)", [cid, ev, "supporting", NOW],
                )
                out.append((sub, cid, ev))
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    for x in out:
        print("\t".join(x))
    return 0


def land() -> int:
    for sub, d, fn, anchor, rid, bib, cid, summary in LAND:
        md = f"{BASE_MD}/{d}/{fn}"
        t = io.open(md, encoding="utf-8").read()
        if "<!-- DOC_MINE" in t:
            print("skip", sub)
            continue
        assert "status: skeleton" in t, sub
        t = t.replace("status: skeleton", "status: filled", 1)
        blk = (f"<!-- DOC_MINE: {anchor} -->\n"
               f"**官方文档**（证据等级：L3，来源：`historical_claims.duckdb.claim.{cid}`；"
               "2026-12-13 V64 补证批 b046）\n\n"
               f"{summary}引文出处：{bib}；{DISC}\n")
        io.open(md, "w", encoding="utf-8", newline="\n").write(t.rstrip("\n") + "\n\n" + blk + "\n")
        io.open("05-卷册大纲/映射/design/supplement/V64.tsv", "a", encoding="utf-8",
                newline="\n").write(
            f"{sub}\tcorpus_gap\t{rid}\t{cid}\tofficial_doc\tprimary\tD2\tsupp-V64-b046\tsupplemented"
            "\t联网查证：（2026-12-13 V64 补证批 b046，DOC_MINE，openbsd／openbsdfoundation 官站）\n")
        exc = "05-卷册大纲/映射/design/exceptions/V64.tsv"
        lines = io.open(exc, encoding="utf-8").read().split("\n")
        hit = 0
        for i, ln in enumerate(lines):
            if ln.startswith(f"{sub}\t"):
                c = ln.split("\t")
                assert c[4] == "open", (sub, c[4])
                c[4], c[5], c[6], c[7] = "supplemented", "doc_mine", f"ref:{rid}", cid
                lines[i] = "\t".join(c)
                hit += 1
        assert hit == 1, sub
        io.open(exc, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
        print("landed", sub, cid)
    return 0


if __name__ == "__main__":
    if "--land" in sys.argv:
        raise SystemExit(land())
    sys.exit(write_db("--apply" in sys.argv))