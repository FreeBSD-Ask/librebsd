#!/usr/bin/env python3
"""P3 语料域抽取器：只读打开 claim／存疑库，按声明谓词输出 formal/data/*.tsv。

用法：
    python extract_corpus.py            # 抽取并写 data/
    python extract_corpus.py --check    # 只报告行数与缺口，不写盘

只读纪律：connect(read_only=True)；不建表、不写库、不改索引。
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
REPO = BASE.parents[3]
CLAIMS_DB = REPO / "04-现代研究文献" / "historical_claims.duckdb"
DOUBTS_DB = REPO / "04-现代研究文献" / "06-存疑数据库" / "doubts_standalone.duckdb"
CORPUS_DATE = "2026-11-20"

TYPE_RANK = {"FACT": 1, "INTERPRETATION": 2, "CAUSAL_CLAIM": 2, "CONTROVERSY": 3}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_tsv(name: str, columns: list[str], rows: list[tuple]) -> dict[str, object]:
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / name
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(columns)
        for row in rows:
            writer.writerow(["" if value is None else value for value in row])
    return {"file": name, "rows": len(rows), "sha256": sha256(path)}


def build() -> tuple[list[dict[str, object]], dict[str, list]]:
    import duckdb

    con = duckdb.connect(str(CLAIMS_DB), read_only=True)
    con.execute("SET TimeZone='Asia/Shanghai'")

    claims = con.execute(
        """
        with cc as (select claim_id from claim where substr(created_at,1,10) = ?)
        select c.claim_id, c.status, c.claim_type, c.evidence_level,
               (select count(*) from claim_evidence ce where ce.claim_id = c.claim_id) as supports,
               (select count(*) from claim_evidence ce where ce.claim_id = c.claim_id and ce.role = 'contradicting') as contradicting,
               (select count(distinct e.source_id) from claim_evidence ce join evidence e using(evidence_id) where ce.claim_id = c.claim_id) as sources,
               (select count(*) from source_independence si
                  where si.source_a in (select e.source_id from claim_evidence ce join evidence e using(evidence_id) where ce.claim_id = c.claim_id)
                    and si.source_b in (select e.source_id from claim_evidence ce join evidence e using(evidence_id) where ce.claim_id = c.claim_id)) as reldups,
               coalesce(c.reviewed_by,'') as reviewed_by,
               coalesce(c.parent_claim_id,'') as parent_claim_id,
               coalesce(c.evidence_link_status,'') as evidence_link_status,
               coalesce((select string_agg(sec_ref, ';') from (
                  select distinct 'V' || printf('%02d', sc.vol) || '-C' || printf('%02d', sc.ch) sec_ref
                  from claim_evidence ce2 join evidence e2 using(evidence_id) join source_chapter sc on sc.source_id = e2.source_id
                  where ce2.claim_id = c.claim_id order by sec_ref) t), '') as section_ref
        from cc join claim c using(claim_id)
        order by c.claim_id
        """,
        [CORPUS_DATE],
    ).fetchall()
    claim_rows = []
    for cid, status, ctype, level, supports, contradicting, sources, reldups, reviewed, parent, link, section_ref in claims:
        independent = max(1, (sources or 1) - (reldups or 0)) if (sources or 0) > 0 else 0
        claim_rows.append((cid, status, ctype, level, supports, contradicting, sources, independent, reviewed, parent, link, section_ref))

    citations = con.execute(
        """
        with cc as (select claim_id from claim where substr(created_at,1,10) = ?)
        select ce.claim_id, ce.evidence_id, e.source_id, coalesce(e.anchor,''), coalesce(e.quote,''), coalesce(e.event_date,'')
        from cc join claim_evidence ce using(claim_id) join evidence e using(evidence_id)
        order by ce.claim_id, ce.evidence_id
        """,
        [CORPUS_DATE],
    ).fetchall()
    citation_rows = [
        (eid, cid, sid, anchor, hashlib.sha256(quote.encode("utf-8")).hexdigest(), len(quote), event_date)
        for cid, eid, sid, anchor, quote, event_date in citations
    ]

    sources = con.execute(
        """
        with srcs as (
          select distinct e.source_id from claim c
          join claim_evidence ce using(claim_id) join evidence e using(evidence_id)
          where substr(c.created_at,1,10) = ?
        )
        select s.source_id, coalesce(rs.source_type,''), coalesce(rs.carrier,''), rs.source_layer,
               rs.first_hand, coalesce(rs.reliability_grade,''), coalesce(rs.local_path,''),
               coalesce(rs.provenance_url,''), coalesce(rs.provenance_commit,''),
               coalesce(rs.provenance_archive,''), coalesce(rs.content_hash,'')
        from srcs s left join raw_source rs using(source_id)
        order by s.source_id
        """,
        [CORPUS_DATE],
    ).fetchall()

    sections = con.execute(
        """
        with srcs as (
          select distinct e.source_id from claim c
          join claim_evidence ce using(claim_id) join evidence e using(evidence_id)
          where substr(c.created_at,1,10) = ?
        ),
        pairs as (
          select distinct sc.vol, sc.ch, s.source_id, ce.claim_id, c.claim_type, x.independent
          from srcs s join source_chapter sc using(source_id)
          join evidence e on e.source_id = s.source_id
          join claim_evidence ce on ce.evidence_id = e.evidence_id
          join claim c on c.claim_id = ce.claim_id and substr(c.created_at,1,10) = ?
          join (select ce2.claim_id, 1 as independent from claim_evidence ce2 group by 1) x on x.claim_id = c.claim_id
        )
        select vol, ch, count(distinct claim_id) claim_count,
               string_agg(distinct claim_type, ',') types,
               max(case claim_type when 'CONTROVERSY' then 3 when 'INTERPRETATION' then 2 when 'CAUSAL_CLAIM' then 2 else 1 end) strength
        from pairs group by vol, ch order by vol, ch
        """,
        [CORPUS_DATE, CORPUS_DATE],
    ).fetchall()
    narrative_rows = [
        (f"V{vol:02d}-C{ch:02d}", vol, ch, count, types, strength, 1 + min(max_sources, 2))
        for vol, ch, count, types, strength in sections
        for max_sources in [
            con.execute(
                """
                select coalesce(max(independent),1) from (
                  select count(distinct e.source_id) independent
                  from source_chapter sc
                  join evidence e on e.source_id = sc.source_id
                  join claim_evidence ce on ce.evidence_id = e.evidence_id
                  join claim c on c.claim_id = ce.claim_id and substr(c.created_at,1,10) = ?
                  where sc.vol = ? and sc.ch = ?
                  group by ce.claim_id)
                """,
                [CORPUS_DATE, vol, ch],
            ).fetchone()[0]
        ]
    ]

    periods = con.execute(
        "select period_id, name, year_start, year_end, coalesce(note,'') from historical_period order by year_start, period_id"
    ).fetchall()
    period_rows = []
    for index, (pid, name, start, end, note) in enumerate(periods, start=1):
        overlaps = [
            other[0]
            for other in periods
            if other[0] != pid and start <= other[3] and other[2] <= end
        ]
        declared = 1 if overlaps and ("交叠" in note or any(
            "交叠" in other[4] and pid in other[4] for other in periods if other[0] != pid
        )) else 0
        period_rows.append((pid, name, start, end, index, ";".join(overlaps), declared))
    con.close()

    dcon = duckdb.connect(str(DOUBTS_DB), read_only=True)
    doubts = dcon.execute(
        """
        select id, 'current' scope, coalesce(doubt_type,''), coalesce(resolution_status,''),
               case when coalesce(resolution_summary,'') = '' then 0 else 1 end,
               case when coalesce(resolution_evidence,'') = '' then 0 else 1 end,
               coalesce(review_round,''), coalesce(dual_marker_id,'')
        from doubts_to_resolve
        union all
        select id, 'archive' scope, coalesce(doubt_type,''), coalesce(resolution_status,''),
               case when coalesce(resolution_summary,'') = '' then 0 else 1 end,
               case when coalesce(resolution_evidence,'') = '' then 0 else 1 end,
               coalesce(review_round,''), '' dual_marker_id
        from doubts_archive_20260924
        order by scope, id
        """
    ).fetchall()
    reviews = dcon.execute(
        "select id, doubt_id, coalesce(review_round,''), coalesce(review_action,''), case when coalesce(review_notes,'') = '' then 0 else 1 end from doubt_review_log order by id"
    ).fetchall()
    dcon.close()

    interpretations = [
        (row[0], row[2], row[1], row[6], row[3])
        for row in claim_rows
        if row[2] != "FACT"
    ]
    interp_rows = [(f"claim:{cid}", "claim_interpretation", ctype, status, f"sources={sources} level={level}") for cid, ctype, status, sources, level in interpretations]

    con = duckdb.connect(str(CLAIMS_DB), read_only=True)
    controversies = con.execute(
        "select controversy_id, coalesce(title,''), coalesce(status,''), case when coalesce(adjudication,'') = '' then 0 else 1 end from controversy order by controversy_id"
    ).fetchall()
    con.close()
    interp_rows += [(f"controversy:{cid}", "controversy", status, status, f"adjudication={adj} {title[:60]}") for cid, title, status, adj in controversies]

    con = duckdb.connect(str(CLAIMS_DB), read_only=True)
    mapped = con.execute(
        """
        select count(distinct ce.claim_id) from claim c
        join claim_evidence ce using(claim_id) join evidence e using(evidence_id)
        join source_chapter sc on sc.source_id = e.source_id
        where substr(c.created_at,1,10) = ?
        """,
        [CORPUS_DATE],
    ).fetchone()[0]
    no_event_date = con.execute(
        """
        select count(*) from claim c
        join claim_evidence ce using(claim_id) join evidence e using(evidence_id)
        where substr(c.created_at,1,10) = ? and (e.event_date is null or e.event_date = '')
        """,
        [CORPUS_DATE],
    ).fetchone()[0]
    con.close()
    claim_total = len(claim_rows)
    gaps = [
        ("claim_without_section", claim_total - mapped),
        ("claim_without_reviewed_by", sum(1 for row in claim_rows if not row[8])),
        ("doubt_resolved_without_basis", sum(1 for row in doubts if row[3] == "resolved" and not row[5])),
        ("evidence_without_event_date", no_event_date),
        ("review_without_id", sum(1 for row in reviews if not row[0])),
    ]
    return (
        [
            {"table": "provenance", "columns": ["source_id", "source_type", "carrier", "source_layer", "first_hand", "reliability_grade", "local_path", "provenance_url", "provenance_commit", "provenance_archive", "content_hash"], "rows": sources},
            {"table": "claims", "columns": ["claim_id", "status", "claim_type", "evidence_level", "supports", "contradicting", "sources", "independent_sources", "reviewed_by", "parent_claim_id", "evidence_link_status", "section_ref", "doubt_ref"], "rows": [row + ("",) for row in claim_rows]},
            {"table": "citations", "columns": ["evidence_id", "claim_id", "source_id", "anchor", "quote_sha256", "quote_len", "event_date"], "rows": citation_rows},
            {"table": "narrative", "columns": ["narrative_id", "vol", "ch", "claim_count", "claim_types", "strength", "evidence_strength"], "rows": narrative_rows},
            {"table": "periods", "columns": ["period_id", "name", "year_start", "year_end", "order_index", "overlaps", "declared_overlap"], "rows": period_rows},
            {"table": "doubts", "columns": ["doubt_id", "scope", "doubt_type", "status", "has_summary", "has_basis", "review_round", "dual_marker_id"], "rows": doubts},
            {"table": "reviews", "columns": ["review_id", "doubt_id", "review_round", "action", "has_notes"], "rows": reviews},
            {"table": "interpretations", "columns": ["id", "kind", "label", "status", "detail"], "rows": interp_rows},
        ],
        {"claims_total": claim_total, "claims_mapped": mapped, "archive_rows": sum(1 for row in doubts if row[1] == "archive"), "gaps": gaps},
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="P3 语料域抽取器（只读）")
    parser.add_argument("--check", action="store_true", help="只打印行数与缺口，不写盘")
    args = parser.parse_args()

    tables, summary = build()
    if args.check:
        for table in tables:
            print(f"{table['table']:16s} {len(table['rows'])}")
        print("summary:", json.dumps(summary, ensure_ascii=False))
        return 0

    manifest = [write_tsv(table["table"] + ".tsv", table["columns"], table["rows"]) for table in tables]
    snapshot = {
        "corpus_date": CORPUS_DATE,
        "claims_db": str(CLAIMS_DB.relative_to(REPO)).replace("\\", "/"),
        "claims_db_sha256": sha256(CLAIMS_DB),
        "doubts_db": str(DOUBTS_DB.relative_to(REPO)).replace("\\", "/"),
        "doubts_db_sha256": sha256(DOUBTS_DB),
        "files": manifest,
        "summary": summary,
    }
    fingerprint_source = "".join(item["sha256"] for item in sorted(manifest, key=lambda item: item["file"]))
    snapshot["fingerprint"] = hashlib.sha256(fingerprint_source.encode("ascii")).hexdigest()
    (DATA / "snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: snapshot[k] for k in ("fingerprint", "summary")}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
