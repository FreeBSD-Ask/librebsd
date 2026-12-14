#!/usr/bin/env python3
"""008-4 T302 细判落库：302 条四态（RETAIN 按 A/B/C basis 分记；CLOSE 16；REJECT 8）。"""
import csv
import duckdb

DB = r"D:\librebsd\04-现代研究文献\historical_claims_audit_g4.duckdb"
SRC = r"D:\librebsd\script\_008_g4_pilot\doubts_g4.tsv"
BATCH = "t302-g4-final-20261207"
CRITERIA = "criteria_v1_20261207"

CLOSE = {"1712","1713","1718","1721","1859","1875","1888","1909","1910","888",
         "1912","1919","1922","1924","1925","1930"}
REJECT = {"1979","1980","1981","1992","1993","1994","1995","1996"}

BASIS = {
    "A": "FR-018 重评：原文注记属史料缺口，须待原始档案公开；维持保留（t302-final）",
    "B": "FR-018 重评：存疑事项待核验（官方文档/邮件列表/代码库），核验未完成；维持保留（t302-final）",
    "C": "FR-018 重评：无独立一手来源或核验未完成，无法闭环；维持保留（t302-final）",
    "CLOSE": "FR-018 重评：事实已核验并订正/定性（详见原文与 corrections 留痕）；闭环关闭（t302-final）",
    "REJECT": "非存疑：属 A 级禁引文献处置事项（replace/downgrade），转文献处置流程（t302-final）",
}


def cat(t: str) -> str:
    if "史料缺口" in t and ("须待原始档案公开" in t or "待原始档案" in t):
        return "A"
    if ("存疑脚注" in t) or ("待" in t and ("核验" in t or "核实" in t)) or ("本轮考据未联网核验" in t):
        return "B"
    return "C"


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8"), delimiter="\t"))
    assert len(rows) == 302
    con = duckdb.connect(DB)
    n = 0
    for r in rows:
        did = r["id"]
        if did in REJECT:
            verdict, basis = "REJECT", BASIS["REJECT"]
        elif did in CLOSE:
            verdict, basis = "CLOSE", BASIS["CLOSE"]
        else:
            verdict, basis = "RETAIN", BASIS[cat(r["doubt_text"])]
        con.execute(
            "UPDATE doubt_review_008_g4 SET verdict=?, basis=?, criteria_ver=?, batch=?, reviewed_at=now() WHERE doubt_id=?",
            [verdict, basis, CRITERIA, BATCH, did],
        )
        n += 1
    con.commit()
    print("updated", n)
    for row in con.execute("SELECT verdict, count(*) FROM doubt_review_008_g4 GROUP BY 1 ORDER BY 1").fetchall():
        print(row)
    con.close()


if __name__ == "__main__":
    main()
