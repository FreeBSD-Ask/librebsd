"""写 changelog：T303 44 QUOTE_ANOMALY 逐条归类（零伪造/错源）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T303：44 QUOTE_ANOMALY 逐条归类——零伪造/零错源"
CONTENT = (
    "对 Twenty Years 簇重指后剩余 42 distinct QUOTE_ANOMALY 按 20-gram 重合率＋源文本长度＋拼接分类逐条判性，"
    "写组库表 quote_anomaly_class_g5（批 t303-g5-quote-class-20261208）。分布：SOURCE_CARD_OR_STUB 15（源为 95—1609 字"
    "引用卡/占位桩，全文未入库）／LEGIT_ELLIPSIS_SPLICE 14／MAIL_SUBJECT_UNMATERIALIZED 5（邮件主题未落地）／"
    "SOURCE_EXTRACTION_ARTIFACT 4（quote 正确，源文本 OCR/HTML/跨页瑕疵）／SPLICE_PARTIAL 2／QUOTE_MINOR_PUNCT 2。"
    "结论：残留无一伪造或错源，全属源文本不足或非散文引文。"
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
