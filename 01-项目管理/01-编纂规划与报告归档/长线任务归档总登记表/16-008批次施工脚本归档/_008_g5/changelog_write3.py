"""写 changelog：T303 补源 3 源升级全文，MATCH 3495→3500。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T303：3 源补源升级全文，MATCH 3495→3500（QUOTE 44→39）"
CONTENT = (
    "敏感写（授权 A）。6201（4.4BSD-Lite2 README）／2512（isc.org/bindhistory）／11034（netbsd CSRG-contrib）"
    "三源原仅 95—615 字卡片/桩、全文未入库；抓取真实页→HTML 清洗→references_fulltext.fulltext 按 reference_id "
    "UPDATE→read-back 置 raw_source.text_hash。核验：6201 全 19、2512 全 5 条 quote 源页逐字命中；g5 口径 MATCH "
    "3495→3500（+5）、QUOTE_ANOMALY 44→39（-5），LOCATOR_GAP 141 不变；两库 guard PASS。余 10 CARD_OR_STUB 属硬骨头"
    "（10912 错挂源／2083 JS 空页／2112 版权书／11034 列表格式差异）。审计库新增术后批 t303-g5-supplement-20261208(180)"
    "＋归类批 t303-g5-quote-class-supplement-20261208(37 distinct)。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-08"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        dup = con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone()
        if dup:
            print("already id=", dup[0]); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("attempt", attempt, repr(e)[:100]); time.sleep(2)