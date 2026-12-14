"""写 changelog：008-5 T318 填充 b022 V68 11.5.2（退出声明的两条理由）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b022：V68 11.5.2 skeleton→filled（退出声明的两条理由，投入过多＋回报不足并列）"
CONTENT = (
    "008-5 第二十一例 T318。11.5.2「退出声明的两条理由」：复用 ref 10126（marc.info 原帖 txt），新登记 claim CL-RM-499770"
    "＋EV-SUP-005719（academic_work→学术记载 D1 块 ref10126#0），钉两条并列理由：投入过多（too much effort…bureaucracy involved，"
    "主体为 foundation organizers mentors）＋回报不足（didn't really see enough return in terms of new developers，主体为项目）。"
    "逐字引全句（4 行）＋两条分列（各 2 行），均分行形态保真。论两点并列非递进（and 并置、各成独立理由、主体各为承办者 vs 项目），"
    "故不可压成单一主因；只陈述理由不评价。**坑**：① 锁 b021 残留（tag=supp-V68-b021，pid 36912 我批次，TTL 3h），release --force 后 acquire b022 成功；"
    "② md-bold-spacing FAIL 1（是**两条并存的账** 左缺空格）→改 是 **…**；③ grep '11.5.2-退出声明' 前缀漏匹配致误判 D6 已清，实仍 open，更新台账后消。"
    "**门禁**：V68.11.5.2 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 375→374。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-09"
for attempt in range(6):
    try:
        con = duckdb.connect(DB)
        if con.execute("SELECT id FROM entries WHERE summary=?", [SUMMARY]).fetchone():
            print("already"); con.close(); break
        nid = con.execute("SELECT coalesce(max(id),0)+1 FROM entries").fetchone()[0]
        eo = con.execute("SELECT coalesce(max(entry_order),0)+1 FROM entries WHERE date=?", [today]).fetchone()[0]
        con.execute("INSERT INTO entries(id,date,entry_order,summary,content,created_at) VALUES (?,?,?,?,?,?)",
                    [nid, today, eo, SUMMARY, CONTENT, now])
        print("inserted:", con.execute("SELECT id,entry_order FROM entries WHERE id=?", [nid]).fetchone())
        con.close(); break
    except Exception as e:
        print("retry", repr(e)[:80]); time.sleep(2)