"""008-5 T302 聚焦批 t302-g5-20261208：本组显式切片(第01/04/13/50/68卷) 22 条非 resolved 疑点四态单评落库。
写入组库 doubt_review_008_g5（与 g9 同 schema）。参数绑定，幂等（先删本批再插）。
"""
import duckdb
import datetime

DB = r"D:\librebsd\04-现代研究文献\historical_claims_audit_g5.duckdb"
BATCH = "t302-g5-20261208"
CRIT = "criteria_v0_20261206"

RETAIN_GAP = "single-review-v0:unresolved-retained;第二独立源/成文记录缺口，待 T306 联网补证"
ROWS = [
    ("3040", "RETAIN", None, "single-review-v0:unresolved-retained;IEEE CS 沿革页同页 1971/1970 两说并存，未获一手裁定，题面保留两说标注"),
    ("3041", "RETAIN", None, "single-review-v0:unresolved-retained;1978 USENIX 更名年份官方页未载，待早期会议录/商标函件一手；题面已按 T317 改题"),
    ("3042", "RETAIN", None, "single-review-v0:unresolved-retained;X3K1 议程两轮检索无一手，列为文献空缺"),
    ("275", "REJECT", None, "single-review-v0:writing-layer-artifact;写作层『辨析』全文(总纲引文+交叉验证)，非独立疑点"),
    ("276", "REJECT", None, "single-review-v0:writing-layer-artifact;写作层『辨析』全文(总纲引文+交叉验证)，非独立疑点"),
    ("295", "REJECT", None, "single-review-v0:writing-layer-artifact;史观层『革命与改革』辨析全文，非可填充疑点"),
    ("3053", "RETAIN", None, "single-review-v0:unresolved-retained;『互动禁令』说无 2005 报道源，该说不写入制度史、仅辨析标注"),
    ("3054", "RETAIN", None, "single-review-v0:unresolved-retained;历年官方页/项目页无『互动禁令』原文，同前无禁令条款"),
    ("3055", "RETAIN", None, "single-review-v0:unresolved-retained;未证说法处置口径待新史料或更高裁定，暂辨节标注"),
    ("3068", "RETAIN", None, "single-review-v0:unresolved-retained;2016 Gentoo 迟来投票无一手文本，标未获确证，再现可重开"),
    ("3058", "RETAIN", None, RETAIN_GAP),
    ("3059", "RETAIN", None, RETAIN_GAP),
    ("3060", "RETAIN", None, RETAIN_GAP),
    ("3061", "RETAIN", None, RETAIN_GAP),
    ("3062", "RETAIN", None, RETAIN_GAP),
    ("3063", "RETAIN", None, RETAIN_GAP),
    ("3064", "RETAIN", None, RETAIN_GAP),
    ("3065", "RETAIN", None, RETAIN_GAP),
    ("3066", "RETAIN", None, RETAIN_GAP),
    ("V50-1000", "RETAIN", None, "single-review-v0:unresolved-retained;比萨饼比喻出处诸说无确证，题面并列诸说"),
    ("V50-1001", "RETAIN", None, "single-review-v0:unresolved-retained;人数与结局随版本变，无公开源记载"),
    ("V50-1002", "RETAIN", None, "single-review-v0:unresolved-retained;轶事本体载体仅口头/邮件，归档仅支撑载体面"),
]
now = datetime.datetime.now().replace(microsecond=0)

con = duckdb.connect(DB)
con.execute("""CREATE TABLE IF NOT EXISTS doubt_review_008_g5(
 doubt_id VARCHAR PRIMARY KEY, verdict VARCHAR, target_uid VARCHAR,
 basis VARCHAR, criteria_ver VARCHAR, batch VARCHAR, reviewed_at TIMESTAMP)""")
con.execute("DELETE FROM doubt_review_008_g5 WHERE batch=?", [BATCH])
for d, v, t, b in ROWS:
    con.execute("INSERT INTO doubt_review_008_g5 VALUES (?,?,?,?,?,?,?)",
                [d, v, t, b, CRIT, BATCH, now])
n = con.execute("SELECT count(*) FROM doubt_review_008_g5 WHERE batch=?", [BATCH]).fetchone()[0]
dist = con.execute("SELECT verdict,count(*) FROM doubt_review_008_g5 WHERE batch=? GROUP BY 1 ORDER BY 1", [BATCH]).fetchall()
print("inserted", n, "dist", dist)
con.close()