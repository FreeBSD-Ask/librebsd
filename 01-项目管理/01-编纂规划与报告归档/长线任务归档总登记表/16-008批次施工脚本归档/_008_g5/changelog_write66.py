"""写 changelog：008-5 T318 填充 b061 V68 4.12.1（未入选者不占一纸档案）。动态 id。幂等。"""
import datetime
import time

import duckdb

DB = "01-项目管理/00-变更记录/changelog.duckdb"
SUMMARY = "008-5 T318 填充 b061：V68 4.12.1 skeleton→filled（沉默面：只公布被接受者）"
CONTENT = (
    "008-5 第六十例 T318。4.12.1「未入选者不占一纸档案」：复用 claim CL-RM-499569（ref 10147，官方文档 L3）免写库；规则句逐字"
    "（“Google will announce the Project Proposals accepted to the Program on the Program Website.”＋“accepted Project Proposals, the text of accepted Project Proposals”）；另引 CL-RM-037242（邮件列表偶现的未入选移植提案，L4）为档案外痕迹之例。"
    "**论**：公布面只含 accepted（提案与组织），落选者无名单无编号无理由→沉默面；旁证三源各有其短（聚合数／自述／随机偶现）；三类沉默（未入选申请者／落选组织／中途退出者）；"
    "后果：录取率只能估、落选去向不可追；**沉默系公布面性质非隐瞒，无记录≠不存在**（0 信任）。限度：只论公开档案、申请总数口径未系统核、偶现证据不估规模。"
    "**坑**：直角 4（注内「」）弯化；md-bold 左/右缺空格连续两次（先并“的”进加粗，再补左侧空格）。"
    "另：4.8.1 所需的 arXiv 调查 claim 因他线活锁（acquire ok:false 五轮）未写库，按纪律停写、改做本节（复用免写库）；arXiv 摘要抓取已存 script/_008_g5，待锁空后补登。"
    "门禁：V68.4.12.1 零 FAIL、subsection-design PASS 3、md-bold 0。V68 skeleton 337→336。"
)
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
today = "2026-12-10"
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
