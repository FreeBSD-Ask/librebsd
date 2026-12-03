"""E-1 W3：邮件族 Parquet→core 合并库派生链（唯一写者，可重跑）。

用法：
  python mail_core_build.py --family freebsd [--parity-core <core>] [--no-date-fix]
  python mail_core_build.py --family netbsd|linux [--apply]
纪律：默认 dry-run；--apply 前目标必须不存在（拒绝覆盖）；失败即停，不删源；
写新库前由调用方跑 `dbtool audit guard` 与专项备份。
FreeBSD 族装载后默认执行 year=100 确定性修正（`--no-date-fix` 可关，便于对照与排障）；
NetBSD／Linux 分支不经过该步骤。
merged 族（OpenBSD／DragonFly／other-bsd／usenet）的升级不走本链（E-3 另办）。
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[3]
MAIL = ROOT / "03-原始史料库" / "11-邮件列表史料"

# family: (kind, source, family_home, core_name)
FAMILIES: dict[str, tuple[str, pathlib.Path, pathlib.Path, str | None]] = {
    "freebsd": ("shards", MAIL / "01-freebsd" / "db", MAIL / "01-freebsd", "freebsd_mail_core.duckdb"),
    "netbsd": ("shards", MAIL / "02-netbsd" / "db", MAIL / "02-netbsd", "netbsd_mail_core.duckdb"),
    "openbsd": ("merged", MAIL / "03-openbsd" / "duckdb" / "openbsd_mail.duckdb", MAIL / "03-openbsd", None),
    "dragonfly": ("merged", MAIL / "04-dragonfly" / "duckdb" / "dragonfly_mail.duckdb", MAIL / "04-dragonfly", None),
    "other-bsd": ("merged", MAIL / "06-other-bsd" / "duckdb" / "other-bsd_mail.duckdb", MAIL / "06-other-bsd", None),
    "usenet": ("merged", MAIL / "07-usenet" / "duckdb" / "usenet_mail.duckdb", MAIL / "07-usenet", None),
    "linux": ("dirs", MAIL / "05-linux-kernel" / "db", MAIL / "05-linux-kernel", "linux_mail_core.duckdb"),
}
EXCLUDE_LINUX = {"linux-mail-core-figures.duckdb", "linux-mail-keyword-hits.duckdb"}

# 目标 messages 除 id 外的 23 列（list_id 与 shard_row_id 首列，source_repo 末列）
MESSAGE_COLS = [
    "message_id", "in_reply_to", "thread_refs", "subject", "from_name", "from_email",
    "to_text", "cc_text", "date", "year", "month", "body", "body_html", "raw_headers",
    "source_file", "source_offset", "archive_url", "msg_hash", "date_local", "quality_flag",
]
PARQUET_COLS = ["list_id", "shard_row_id"] + MESSAGE_COLS + ["source_repo"]

# FreeBSD 族 year=100 确定性修正表（99 行）。id → (message_id, 修正年份；None 表示四列置 NULL)。
# 数据来源：007-E-并行会话台账.md 的 E6-F1 行与 changelog id 3768（2026-12-03 处置终态），
# 非本次臆造：99 行源邮件 Date 头为 SMI-8.6 千年虫写法（如 “Date: Sat, 1 Jan 100 ...”），
# 以 Received／Message-Id／归档路径三源互证；93 行改年份（2000×87／2001×5／1998×1），
# 6 行时钟冲突不可确证，date／date_local／year／month 置 NULL。
# id 为 E6-F1 落库后的终态 core id（供核对）；重建时 core.id 由 row_number 重新分配，
# 故执行时以 message_id（跨重建稳定）匹配，id 仅作登记与核对。
FREEBSD_YEAR_FIX: dict[int, tuple[str, int | None]] = {
    37143: ("200001050016.LAA13384@peppermint.national.com.au", 2000),
    327870: ("200004151929.VAA23075@mail.tellique.de", 2000),
    328079: ("200004271832.UAA26106@rzbcosv0.rz.tu-bs.de", 2000),
    341043: ("MDAEMON-F200109141233.AA332495md50000038462@coveryourbases.com", 2001),
    389726: ("MDAEMON-F200109141243.AA435507md50000038591@coveryourbases.com", 2001),
    512382: ("200012162258.XAA06983@mordillo", None),
    535050: ("199803150815.JAA00316@yacht.domestic.de", 1998),
    562782: ("200001011616.RAA23768@frizzantino.TechFak.Uni-Bielefeld.DE", 2000),
    562790: ("200001011819.TAA24115@frizzantino.TechFak.Uni-Bielefeld.DE", 2000),
    563032: ("200001050034.TAA21483@qnx.com", 2000),
    563160: ("200001060927.UAA03779@avalon.reed.wattle.id.au", 2000),
    563213: ("200001062041.HAA04552@avalon.reed.wattle.id.au", 2000),
    563215: ("200001062100.IAA04692@avalon.reed.wattle.id.au", 2000),
    563321: ("200001071244.XAA05570@avalon.reed.wattle.id.au", 2000),
    563322: ("200001071246.XAA05593@avalon.reed.wattle.id.au", 2000),
    563325: ("200001071252.XAA05648@avalon.reed.wattle.id.au", 2000),
    563607: ("200001110908.LAA06044@oskar.dev.nanoteq.co.za", 2000),
    563957: ("200001162250.XAA24355@sister.ludd.luth.se", 2000),
    574162: ("CMM.0.90.0.968938842.bygg@nic.cafax.se", 2000),
    575272: ("200010211506.KAA80644@ppp-207-193-1-189.kscymo.swbell.net", 2000),
    575343: ("200010230622.BAA85436@ppp-208-188-201-53.dialup.kscymo.swbell.net", 2000),
    575628: ("200010262229.RAA97309@ppp-207-193-1-81.kscymo.swbell.net", 2000),
    575938: ("200011040809.CAA13687@A010-0935.KSCY.splitrock.net", 2000),
    576026: ("200011071339.HAA08324@ppp-207-193-0-166.kscymo.swbell.net", 2000),
    677306: ("200001070110.TAA22445@earth.execpc.com", 2000),
    679051: ("200006081927.VAA08359@guppy.evolunet.com", 2000),
    685720: ("MDAEMON-F200109141243.AA434365md50000038589@coveryourbases.com", 2001),
    685721: ("MDAEMON-F200109141253.AA531894md50000038627@coveryourbases.com", 2001),
    971995: ("200012162234.XAA06649@mordillo", None),
    972007: ("200012162311.AAA07085@mordillo", None),
    1039203: ("200001042106.QAA06130@skynet.ctr.columbia.edu", 2000),
    1039530: ("200001170558.HAA19865@oskar.dev.nanoteq.co.za", 2000),
    1039533: ("200001170605.IAA20072@oskar.dev.nanoteq.co.za", 2000),
    1039535: ("200001170640.IAA21126@oskar.dev.nanoteq.co.za", 2000),
    1040417: ("200002221616.RAA25701@cygnus-x1.we.lc.ehu.es", 2000),
    1045830: ("200008231520.RAA06321@sol.we.lc.ehu.es", 2000),
    1046267: ("CMM.0.90.0.968938842.bygg@nic.cafax.se", 2000),
    1046490: ("200009210653.IAA03944@sol.we.lc.ehu.es", 2000),
    1047160: ("200010260126.UAA94395@ppp-207-193-3-44.kscymo.swbell.net", 2000),
    1090384: ("200003171952.LAA16188@carbon.laserlab.com", 2000),
    1091722: ("200010290739.AAA20496@carbon.laserlab.com", 2000),
    1143146: ("200012162301.AAA07003@mordillo", None),
    1158923: ("200001050016.LAA13384@peppermint.national.com.au", 2000),
    1160873: ("200007051106312.SM01220@durango.picus.com", 2000),
    1195091: ("200010062316.SAA03983@mars.galstar.com", 2000),
    1225545: ("20000519192449.14236.qmail@cancer.ecst.csuchico.edu", 2000),
    1225802: ("200006171845.LAA02449@mina.soco.agilent.com", 2000),
    1226435: ("20000816173555.BCBC337C2E8@hub.freebsd.org", 2000),
    1226448: ("20000817061825.C3C9437B753@hub.freebsd.org", 2000),
    1341170: ("200005222215.AAA26890@guppy.evolunet.com", 2000),
    1341179: ("200005231642.SAA03454@guppy.evolunet.com", 2000),
    1341182: ("200005231835.UAA04400@guppy.evolunet.com", 2000),
    1341690: ("200007182222.AAA14545@guppy.evolunet.com", 2000),
    1341694: ("200007182356.BAA14966@guppy.evolunet.com", 2000),
    1360746: ("200004111854.SM00152@pop.mlg.globalinfo.net", 2000),
    1360761: ("200004130831.SM00108@pop.mlg.globalinfo.net", 2000),
    1360772: ("200004142038.SM00060@pop.mlg.globalinfo.net", 2000),
    1572036: ("200004151147.HAA07106@shell.clark.net", 2000),
    1577339: ("200008161722.KAA27133@heceta.tfm.com", 2000),
    1579225: ("200010292147.PAA01771@ppp-207-193-0-236.kscymo.swbell.net", 2000),
    1619239: ("200004290138.e3T1coZ06269@atom.krasnoyarsk.su", 2000),
    1985699: ("200012162302.AAA07019@mordillo", None),
    1985778: ("200012162304.AAA07037@mordillo", None),
    2088970: ("200001011725.JAA21247@netcom.com", 2000),
    2089043: ("200001021757.JAA16707@netcom.com", 2000),
    2089178: ("200001032124.NAA12544@r2d2.netouch.net", 2000),
    2091050: ("200001230923.BAA03752@tera.com", 2000),
    2091850: ("200003012335.AAA27891@rzpool01.rz.tu-bs.de", 2000),
    2093642: ("200004021417660.SM00209@strictlyhosting.com", 2000),
    2093657: ("200004022049.NAA16345@tera.com", 2000),
    2094102: ("200005071946.OAA67949@tim.281.com", 2000),
    2094839: ("200005112349.QAA15599@tera.com", 2000),
    2095266: ("200005211854.LAA21992@tera.com", 2000),
    2095724: ("200006122018.NAA01682@tera.com", 2000),
    2095805: ("200006130333.UAA02171@tera.com", 2000),
    2097387: ("200008011829.LAA25962@tera.com", 2000),
    2097861: ("200008041718.KAA28140@tera.com", 2000),
    2097874: ("200008041746.KAA28187@tera.com", 2000),
    2100601: ("200009250028.TAA21748@sneety.insync.net", 2000),
    2102734: ("200011200725.PAA02743@ns.wbi.ph", 2000),
    2165801: ("200001311221.HAA20316@easeway.com", 2000),
    2166224: ("200004021417660.SM00209@strictlyhosting.com", 2000),
    2166530: ("200005121632.MAA04341@easeway.com", 2000),
    2166800: ("200006070622.PAA25984@tellurus.tellurian.com.au", 2000),
    2167076: ("200006271504.LAA23677@easeway.com", 2000),
    2169767: ("200011301732.MAA08853@easeway.com", 2000),
    2169802: ("200012010409.XAA10308@easeway.com", 2000),
    2192996: ("200009100915.UAA03343@avalon.reed.wattle.id.au", 2000),
    2212287: ("20000228032049.3C6D199E06@waltz.rahul.net", 2000),
    2237848: ("200001310247.VAA16477@laker.net", 2000),
    2238134: ("20000228140450.4471C99DE4@waltz.rahul.net", 2000),
    2241786: ("200005212155.WAA26472@aaaaaaaa.demon.co.uk", 2000),
    2242200: ("200006021230.OAA20098@www.menzor.dk", 2000),
    2242221: ("200006031550.QAA21240@aaaaaaaa.demon.co.uk", 2000),
    2250559: ("E13r5vK-0004m2-00@relay.connectionsusa.com", 2000),
    2308280: ("200001091231.OAA13976@hifi.cris.net", 2000),
    2308295: ("200001131321.PAA09168@hifi.cris.net", 2000),
    2308444: ("200005031314.PAA02534@father.ludd.luth.se", 2000),
    2309226: ("MDAEMON-F200109141233.AA333065md50000038463@coveryourbases.com", 2001),
}


def print_date_fix_plan() -> None:
    years: dict[int, int] = {}
    nulls: list[int] = []
    for rid, (_mid, year) in FREEBSD_YEAR_FIX.items():
        if year is None:
            nulls.append(rid)
        else:
            years[year] = years.get(year, 0) + 1
    detail = "／".join(f"→{y} {years[y]} 行" for y in sorted(years))
    ids = sorted(FREEBSD_YEAR_FIX)
    id_head = "、".join(str(i) for i in ids[:10])
    null_ids = "、".join(str(i) for i in sorted(nulls))
    print(f"  [freebsd] year=100 修正（默认开启，--no-date-fix 关闭）：{len(FREEBSD_YEAR_FIX)} 行"
          f" = 改年份 {sum(years.values())} 行（{detail}）＋置 NULL {len(nulls)} 行")
    print(f"    id 摘要：{id_head} … 共 {len(ids)} 个；置 NULL id：{null_ids}")


def freebsd_date_fix(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    """FreeBSD 族 core 装载后的确定性修正：year=100 的 99 行（E6-F1／changelog 3768）。

    只改年份：date／date_local 的年份前缀原位替换（保留月日时分秒与时区偏移），
    year 写修正年份，month 不动；6 行不可确证者 date／date_local／year／month 置 NULL。
    幂等：第二次调用时已无 year=100 待修行，直接返回零。非 99 行命中即停（失败即停）。
    """
    mid_year: dict[str, int | None] = {}
    for mid, year in FREEBSD_YEAR_FIX.values():
        if mid_year.setdefault(mid, year) != year:
            raise SystemExit(f"[freebsd] 修正表 message_id 冲突：{mid}")
    con.execute("CREATE OR REPLACE TEMP TABLE _yfix(message_id VARCHAR, new_year VARCHAR)")
    con.executemany(
        "INSERT INTO _yfix VALUES (?, ?)",
        [(mid, "" if year is None else str(year)) for mid, year in mid_year.items()],
    )
    broken = con.execute(
        "SELECT COUNT(*) FROM c.messages m JOIN _yfix v ON m.message_id = v.message_id"
        " WHERE TRY_CAST(m.year AS INTEGER) = 100"
    ).fetchone()[0]
    if broken == 0:
        print("  [freebsd] year=100 修正：无待修行（已修正或本次重建未出现）")
        return {"planned": len(FREEBSD_YEAR_FIX), "broken": 0, "fixed": 0, "nulled": 0}
    fixed = con.execute(
        "UPDATE c.messages AS m SET year = v.new_year,"
        " date = CASE WHEN m.date IS NULL THEN NULL"
        " ELSE regexp_replace(m.date, '^[0-9]{4}', v.new_year) END,"
        " date_local = CASE WHEN m.date_local IS NULL THEN NULL"
        " ELSE regexp_replace(m.date_local, '^[0-9]{4}', v.new_year) END"
        " FROM _yfix v WHERE m.message_id = v.message_id AND v.new_year <> ''"
        " AND TRY_CAST(m.year AS INTEGER) = 100"
    ).fetchone()[0]
    nulled = con.execute(
        "UPDATE c.messages AS m SET date = NULL, date_local = NULL, year = NULL, month = NULL"
        " FROM _yfix v WHERE m.message_id = v.message_id AND v.new_year = ''"
        " AND TRY_CAST(m.year AS INTEGER) = 100"
    ).fetchone()[0]
    print(f"  [freebsd] year=100 修正：命中 {broken} 行 → 改年份 {fixed} 行、置 NULL {nulled} 行")
    if (broken, fixed, nulled) != (99, 93, 6):
        raise SystemExit(
            f"[freebsd] year=100 修正行数不符（期望 99/93/6，实得 {broken}/{fixed}/{nulled}），拒绝继续"
        )
    return {"planned": len(FREEBSD_YEAR_FIX), "broken": broken, "fixed": fixed, "nulled": nulled}


def discover(family: str) -> list[pathlib.Path]:
    kind, src, _home, _core = FAMILIES[family]
    if kind == "merged":
        return [src] if src.is_file() else []
    files = sorted(src.glob("*.duckdb"))
    if family == "linux":
        files = [f for f in files if f.name not in EXCLUDE_LINUX]
    return files


def plan(family: str, con: duckdb.DuckDBPyConnection) -> dict:
    files = discover(family)
    if not files:
        raise SystemExit(f"[{family}] 源库为空：{FAMILIES[family][1]}")
    rows: list[dict] = []
    lists: dict[str, dict] = {}
    for f in files:
        con.execute("ATTACH ? AS t (READ_ONLY)", [str(f)])
        try:
            has_lists = con.execute("SELECT COUNT(*) FROM t.messages").fetchone()[0] >= 0
            con.execute("SELECT 1 FROM t.lists LIMIT 1").fetchall()
        except Exception:  # noqa: BLE001
            has_lists = False
        msg_rows = con.execute("SELECT COUNT(*) FROM t.messages").fetchone()[0]
        if has_lists:
            for list_id, list_name in con.execute("SELECT list_id, list_name FROM t.lists").fetchall():
                lists.setdefault(list_name, {"src_ids": [], "msg_rows": 0})
                lists[list_name]["src_ids"].append(f"{f.stem}:{list_id}")
        con.execute("DETACH t")
        rows.append({"file": str(f), "msg_rows": msg_rows, "has_lists": has_lists})
    ordered = sorted(lists.keys())
    mapping = {name: i + 1 for i, name in enumerate(ordered)}
    no_lists = [r for r in rows if not r["has_lists"]]
    for r in no_lists:
        mapping[pathlib.Path(r["file"]).stem] = len(mapping) + 1
    return {"family": family, "files": rows, "lists": mapping,
            "total_rows": sum(r["msg_rows"] for r in rows), "no_lists": len(no_lists)}


def print_plan(p: dict) -> None:
    print(f"[{p['family']}] 源库 {len(p['files'])} 个，messages 合计 {p['total_rows']} 行")
    print(f"  lists 全局 {len(p['lists'])} 个（按 list_name 排序重分配 list_id 1..{len(p['lists'])}）；无 lists 库 {p['no_lists']} 个")
    for r in p["files"][:5]:
        print(f"    {pathlib.Path(r['file']).name}: {r['msg_rows']} 行" + ("" if r["has_lists"] else "（无 lists 表）"))
    if len(p["files"]) > 5:
        print(f"    ... 另 {len(p['files']) - 5} 库")


def parity(con: duckdb.DuckDBPyConnection, p: dict, core: pathlib.Path) -> int:
    con.execute("ATTACH ? AS c (READ_ONLY)", [str(core)])
    core_lists = dict(con.execute("SELECT list_name, list_id FROM c.lists").fetchall())
    core_n = con.execute("SELECT COUNT(*) FROM c.messages").fetchone()[0]
    con.execute("DETACH c")
    bad = 0
    if core_lists != p["lists"]:
        bad += 1
        diff = {k: (p["lists"].get(k), core_lists.get(k)) for k in set(p["lists"]) | set(core_lists)
                if p["lists"].get(k) != core_lists.get(k)}
        print(f"  [FAIL] lists 映射不一致 {len(diff)} 项，样例：{list(diff.items())[:5]}")
    else:
        print(f"  [PASS] lists 映射 {len(p['lists'])} 项逐项一致")
    if core_n != p["total_rows"]:
        bad += 1
        print(f"  [FAIL] 行数：计划 {p['total_rows']} vs core {core_n}")
    else:
        print(f"  [PASS] 行数守恒 {p['total_rows']}")
    return 0 if bad == 0 else 1


def select_expr(family: str, file_path: pathlib.Path, has_lists: bool, list_id: int | None) -> str:
    if family == "linux":
        missing = {"body_html", "raw_headers", "source_file", "source_offset", "archive_url"}
        cols = []
        for c in MESSAGE_COLS:
            if c == "message_id":
                cols.append("COALESCE(NULLIF(m.message_id, ''), 'sha256:' || m.msg_hash) AS message_id")
            elif c in missing:
                cols.append(f"NULL AS {c}")
            else:
                cols.append(f'm."{c}"')
    else:
        cols = [f'm."{c}"' for c in MESSAGE_COLS]
    if family == "linux":
        src_repo = f"'{family}'"
    else:
        src_repo = "m.source_repo"
    if has_lists:
        return (
            f"SELECT mp.list_id AS list_id, CAST(m.id AS VARCHAR) AS shard_row_id, "
            + ", ".join(cols)
            + f", {src_repo} AS source_repo FROM t.messages m"
            " JOIN t.lists l ON m.list_id = l.list_id"
            " JOIN c.lists mp ON l.list_name = mp.list_name"
        )
    return (
        f"SELECT {list_id} AS list_id, CAST(m.id AS VARCHAR) AS shard_row_id, "
        + ", ".join(cols)
        + f", {src_repo} AS source_repo FROM t.messages m"
    )


def apply_family(family: str, con: duckdb.DuckDBPyConnection, p: dict, fix_dates: bool = True) -> None:
    kind, _src, home, core_name = FAMILIES[family]
    if kind == "merged":
        raise SystemExit(f"[{family}] merged 库升级不走派生链（E-3 另办）")
    core = home / core_name  # type: ignore[operator]
    parquet = home / "parquet"
    stage = home / "parquet_stage"
    if core.exists():
        raise SystemExit(f"[{family}] 目标已存在，拒绝覆盖：{core}")
    reuse_stage = stage.is_dir() and len(list(stage.glob("*.parquet"))) == len(p["files"])
    reuse_pq = parquet.is_dir() and len(list(parquet.iterdir())) == len(p["files"])
    if not reuse_stage:
        stage.mkdir(parents=True)
    t0 = time.time()
    # 先建 core 的 lists 表（定义全局 list_id 映射），供 Parquet 导出按 list_name 取全局 id
    con.execute("ATTACH ? AS c", [str(core)])
    con.execute(
        "CREATE TABLE c.lists(list_id BIGINT PRIMARY KEY, list_name VARCHAR NOT NULL,"
        " project VARCHAR, list_address VARCHAR, category VARCHAR, active VARCHAR,"
        " first_year VARCHAR, last_year VARCHAR, message_count BIGINT, source_type VARCHAR,"
        " archive_url VARCHAR, status VARCHAR, note VARCHAR, shard_file VARCHAR)"
    )
    typed = "date TIMESTAMP, \"year\" INTEGER, \"month\" INTEGER" if family == "linux" else \
        "date VARCHAR, \"year\" VARCHAR, \"month\" VARCHAR"
    con.execute(
        "CREATE TABLE c.messages(id BIGINT PRIMARY KEY, list_id BIGINT NOT NULL,"
        " shard_row_id VARCHAR NOT NULL, message_id VARCHAR, in_reply_to VARCHAR,"
        " thread_refs VARCHAR, subject VARCHAR, from_name VARCHAR, from_email VARCHAR,"
        " to_text VARCHAR, cc_text VARCHAR, " + typed + ","
        " body VARCHAR, body_html VARCHAR, raw_headers VARCHAR, source_file VARCHAR,"
        " source_offset VARCHAR, archive_url VARCHAR, msg_hash VARCHAR, date_local VARCHAR,"
        " quality_flag VARCHAR, source_repo VARCHAR, UNIQUE(message_id, list_id),"
        " FOREIGN KEY (list_id) REFERENCES lists(list_id))"
    )
    con.executemany(
        "INSERT INTO c.lists(list_id, list_name, shard_file) VALUES (?, ?, '')",
        [(lid, name) for name, lid in p["lists"].items()],
    )
    if reuse_stage:
        print(f"  [{family}] 复用 stage（{len(p['files'])} 个 parquet）")
    else:
        for r in p["files"]:
            f = pathlib.Path(r["file"])
            con.execute("ATTACH ? AS t (READ_ONLY)", [str(f)])
            lid = p["lists"].get(f.stem) if not r["has_lists"] else None
            sel = select_expr(family, f, r["has_lists"], lid)
            out = stage / (f.stem + ".parquet")
            con.execute(f"COPY ({sel}) TO ? (FORMAT PARQUET, COMPRESSION ZSTD)", [str(out)])
            con.execute("DETACH t")
        print(f"  [{family}] stage 导出完成（{len(p['files'])} 库）")
    # 逐库写分区 Parquet（每库独立父目录，避免全量物化与目录覆盖）
    if reuse_pq:
        print(f"  [{family}] 复用 Parquet 分区层（{len(p['files'])} 库）")
    else:
        parquet.mkdir(parents=True, exist_ok=True)
        year_fill = "0" if family == "linux" else "''"
        for f in sorted(stage.glob("*.parquet")):
            con.execute(
                "COPY (SELECT * REPLACE (COALESCE(\"year\", " + year_fill + ") AS \"year\")"
                " FROM read_parquet(?)) TO ?"
                ' (FORMAT PARQUET, COMPRESSION ZSTD, PARTITION_BY (list_id, "year"), OVERWRITE_OR_IGNORE)',
                [str(f), str(parquet / f.stem)],
            )
            print(f"  [{family}] 分区写入 {f.stem}")
    # core 装载：逐库 INSERT（避免 9.2M 行全局排序爆内存），id 用 offset 累加
    con.execute("SET preserve_insertion_order=false")
    offset = 0
    for d in sorted(parquet.iterdir()):
        if not d.is_dir():
            continue
        glob = str(d / "**" / "*.parquet")
        nrows = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?, hive_partitioning=true)", [glob]
        ).fetchone()[0]
        con.execute(
            "INSERT INTO c.messages"
            " SELECT ? + row_number() OVER () AS id,"
            "   list_id, shard_row_id, message_id, in_reply_to, thread_refs, subject,"
            "   from_name, from_email, to_text, cc_text, date, \"year\", \"month\", body,"
            "   body_html, raw_headers, source_file, source_offset, archive_url, msg_hash,"
            "   date_local, quality_flag, source_repo"
            " FROM (SELECT TRY_CAST(list_id AS BIGINT) AS list_id,"
            "   CASE WHEN CAST(\"year\" AS VARCHAR) = '__HIVE_DEFAULT_PARTITION__' THEN NULL ELSE TRY_CAST(\"year\" AS INTEGER) END AS \"year\","
            "   * EXCLUDE (list_id, \"year\")"
            "   FROM read_parquet(?, hive_partitioning=true))",
            [offset, glob],
        )
        offset += nrows
        print(f"  [{family}] 装载 {d.name}: {nrows} 行（累计 {offset}）")
    if family == "freebsd" and fix_dates:
        freebsd_date_fix(con)
    con.execute("DETACH c")
    for f in stage.glob("*.parquet"):
        f.unlink()
    stage.rmdir()
    print(f"  [{family}] core 完成：{core}（{time.time() - t0:.1f}s）")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", required=True, choices=sorted(FAMILIES))
    ap.add_argument("--apply", action="store_true", help="写盘（默认 dry-run）")
    ap.add_argument("--parity-core", help="dry-run 时与已建 core 做 parity 对比")
    ap.add_argument("--no-date-fix", action="store_true",
                    help="关闭 FreeBSD 族 year=100 确定性修正（默认开启，仅供对照与排障）")
    args = ap.parse_args()
    con = duckdb.connect(":memory:")
    p = plan(args.family, con)
    print_plan(p)
    if args.family == "freebsd" and not args.no_date_fix:
        print_date_fix_plan()
    _kind, _src, home, core_name = FAMILIES[args.family]
    core = (home / core_name) if core_name else None  # type: ignore[operator]
    parquet = (home / "parquet") if FAMILIES[args.family][0] != "merged" else None  # type: ignore[operator]
    if core is not None:
        print(f"  目标 core: {core}（{'已存在-拒绝覆盖' if core.exists() else '不存在-可写'}）")
    if parquet is not None:
        print(f"  Parquet 目录: {parquet}（{'已存在-拒绝覆盖' if parquet.exists() else '不存在-可写'}）")
    if args.parity_core:
        rc = parity(con, p, pathlib.Path(args.parity_core))
        con.close()
        sys.exit(rc)
    if args.apply:
        apply_family(args.family, con, p, fix_dates=not args.no_date_fix)
    con.close()


if __name__ == "__main__":
    main()
