"""写 changelog：T303 Twenty Years 簇 FK 手术重指。动态取 max(id)+1、max(entry_order)+1（防他线撞号）。
幂等判据：同 summary 已存在则跳过。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T303：Twenty Years 簇 FK 手术重指 21 条，MATCH 3473→3495"
CONTENT = (
    "ykla 授权 A＋「继续」。查明 DuckDB 2.0.1 不支持 DROP CONSTRAINT / ADD FOREIGN KEY，"
    "故整表重建纯子表 claim_evidence（temp→DROP→21 条 evidence.source_id 由 SRC-ref:2007/10784 重指到 SRC-ref:3778→"
    "CREATE TABLE 内联 PK/CHECK/FK→claim/FK→evidence→回填 498 632 行→0 孤儿→单事务 COMMIT，2.7s）。"
    "guard 前后 PASS；重跑 T303 对账：MATCH 3 473→3 495（＋22）、QUOTE_ANOMALY 66→44（−22）、LOCATOR_GAP 141 不变。"
    "组库保留术前批 t303-g5-20261208(207)＋新增术后批 t303-g5-repoint-20261208(185)。"
    "回滚点＝19:51 已验证备份；专项备份因 dbtool backup tar 盘符冒号 bug 失败（留 20261208_195733.json, backup_file=null, 待处置）。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-08"

for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        dup = con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone()
        if dup:
            print("已存在，跳过 id=", dup[0]); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute(
            "INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
            [nid, today, eo, SUMMARY, CONTENT, now])
        chk = con.execute("SELECT id,entry_order,summary FROM entries WHERE id=?", [nid]).fetchone()
        print("inserted:", chk)
        con.close()
        break
    except Exception as e:
        print("attempt", attempt, "fail:", repr(e)[:120])
        time.sleep(2)
else:
    raise SystemExit("6 次重试仍失败")
