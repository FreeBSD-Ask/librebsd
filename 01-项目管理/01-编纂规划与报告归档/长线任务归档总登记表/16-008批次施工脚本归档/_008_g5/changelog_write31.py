"""写 changelog：008-5 T318 填充 b026 V68 11.6.1（免责声明的发布语境）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b026：V68 11.6.1 skeleton→filled（免责声明的发布语境，thesis 据实订正）"
CONTENT = (
    "008-5 第二十五例 T318。11.6 章首节。11.6.1「免责声明的发布语境」：为 ref 11501（Capsicum 提案串）登记 claim "
    "CL-RM-499791＋EV-SUP-005733（mailing_list→D1 块 ref11501#0，抬头学术记载 L4，quote=strictly personal…employers 逐字）。"
    "**0 信任订正 thesis**：设计预设“免责声明嵌在退出声明之后”，实测 ref 10126 退出声明原文止于 volunteers…participate.，**无免责段**"
    "（脚本另加断言 'strictly personal' not in ref10126 通过）；免责句仅见于同批参与者其它帖（Capsicum 帖）。故据实改为：免责声明随帖性质"
    "（个人拟议附免责／组织表态不附）选择性出现。论两层语境（组织表态 vs 个人意见）、免责有无作身份线索、openbsd-misc 半公开渠道使官方性打折。"
    "正文 `>` 引退出声明结尾句（block0 in 10126 True）＋Capsicum 免责句（block1 in 11501 True）。"
    "**坑**：block0 初带前缀省略号“…”非逐字（in False），去省略号后 True；直角 4 弯化；补段达 CJK 1219。锁 release 遇 not_owner 不 --force。"
    "门禁：V68.11.6.1 零 FAIL、subsection-design PASS 3、md-bold/outline-dup 清。V68 skeleton 371→370。"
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