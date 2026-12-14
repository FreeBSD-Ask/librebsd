#!/usr/bin/env python3
"""008-4 本轮批次补记 changelog（T315 台账面）。id／entry_order 动态取 max+1。"""
import time
from datetime import datetime

import duckdb

DB = r"D:\librebsd\01-项目管理\00-变更记录\changelog.duckdb"
DATE = "2026-12-08"

ENTRIES = [
    ("008-4：V75 全卷 12 章 579 题五候选改题落账（g4-b006—b017）",
     "逐章五候选（2 415 条）→预检（尾簇对注册上限／卷内查重／B1/B2/B3/B6／C8a/C8c/D3）→T311 落账（status_pre008＋final）→重签 approved/V75.title.ok（终态 f1b989ff）→第三十九件复核→逐章提交推送。含“的”题由 94.0% 降至 53.9%。"),
    ("008-4：V20 全卷 114 题五候选改题落账（三章，g4-b022）",
     "通用器 _g4_vol_gen.py／_g4_apply_vol.py（dg4_all_uids.tsv 1 900 条映射）；六卷无尾簇注册按默认上限 3 逐条预检；approved/V20.title.ok 重签（14303c69）；第三十九件 FAIL 0。"),
    ("008-4：V30 全卷 208 题五候选改题落账（十三章，g4-b023）",
     "逐章预检落账，订正撞簇 6 处；approved/V30.title.ok 重签（末 dfd046d7）；第三十九件 47 项 FAIL 0。"),
    ("008-4：V44 全卷 360 题五候选改题落账（七章，g4-b024）",
     "逐章预检订正撞簇 11 处；两处候选 U+FFFD 编码损坏在上游修正；approved/V44.title.ok 重签（末 10d45cc5）；第三十九件复跑 FAIL 0。"),
    ("008-4：V47 全卷 132 题五候选改题落账（七章，g4-b025）",
     "全卷拟题一次成 JSON 逐章预检落账；approved/V47.title.ok 重签（末 d3de330f）；第三十九件 FAIL 0。附纯度披露：本批目录 pathspec 误裹本组早年 V75-ch1.tsv（内容与 V75.tsv 一致）。"),
    ("008-4：V48 全卷 271 题五候选改题落账（七章，g4-b026）",
     "逐章预检订正撞簇 4 处；预检器补 C5（U+FFFD）判据；approved/V48.title.ok 重签（末 eb3f0bb6）；第三十九件 FAIL 0。"),
    ("008-4：V66 全卷 236 题五候选改题落账（七章，g4-b027）——dg4 七卷 1 900 小节改题收官",
     "逐章预检订正撞簇 2、B3 1、U+FFFD 1；approved/V66.title.ok 重签（末 d390946f）。dg4 七卷 V20/V30/V44/V47/V48/V66/V75 共 1 900 小节全部完成五候选改题落账（候选台账合计 9 500 条）。"),
    ("claimaudit 补 dg4 七卷 VOL_KW 84 条并全量判 T301 17 925 行（g4-b021）",
     "实测 judge 对 dg4 无词条致 T 恒 2 全 OUT_OF_SCOPE（未写库）；按任务书 §四 逐段追加 V20/V30/V44/V47/V48/V66/V75 词表并重编（fmt/clippy/test＋第五十件 PASS）。全判：QUALIFIED 8／NEEDS_EVIDENCE 1 287／UNDECIDED 5 335／NEEDS_COMPLETION 11 295；池切片路由 856→12 067。"),
    ("008-4：T302 疑库 302 条四态细判落库（g4-b019）",
     "逐条读文判定（自动子节匹配弃用）：RETAIN 278（A 缺口待档 131／B 待核验 70／C 无一手来源 77）、CLOSE 16、REJECT 8（A 级禁引处置）；FR-018 重评完成；guard-path PASS（11de6352）。"),
    ("008-4：T303 原始库哈希对账（g4-b020）＋T305/T316 差异裁定（g4-b028）",
     "claimaudit reconcile --group 4（recon-v1）：231 链接 clean 165，差异 55 唯一行（LOCATOR_GAP 52／MISSING 1／HASH_MISMATCH 1／QUOTE_ANOMALY 1），E 回填 3 claim。逐条复核：哈希不符者原件已变但引文仍在（建议重采集）；缺失者正文为空；引文异常为省略号体例。QUALIFIED 8 人工终判 5 留 3 降（HUMAN_DOWNGRADE）。"),
    ("008-4：T304 LOCATOR_GAP 分析（g4-b029）与 T307 填充就绪评估（g4-b030）",
     "52 条分三类：references_fulltext 28（表名保留字、无 content 列、text_hash 须重抽取）、youtube 合法缺口 21、个案 3。T307 评估：QUALIFIED 仅 5 且小节匹配分仅 2，按 FR-025 不勉强充数，填充前置为 claim 补全/复判与 T317 人工细化。claimaudit verify（FR-022）实跑 PASS（target 23 895 一致）。"),
    ("长线任务总登记表机读块刷新（longline-status --write-block）",
     "21 条线，generated=2026-12-08T02:50；块外内容逐字节未变；--check 全数一致（title3a／claim008 过期告警已入数；TD-033 源缺失线维持 WARN）。"),
]


def main():
    for attempt in range(6):
        try:
            con = duckdb.connect(DB)
            break
        except Exception as e:  # noqa: BLE001
            print("lock retry", attempt, e)
            time.sleep(5)
    else:
        raise SystemExit("changelog 库被占用")
    try:
        nid = con.execute("select coalesce(max(id),0) from entries").fetchone()[0]
        nord = con.execute("select coalesce(max(entry_order),0) from entries where date=?", [DATE]).fetchone()[0]
        now = datetime.now().isoformat(timespec="seconds")
        for i, (summary, content) in enumerate(ENTRIES, 1):
            nid += 1
            nord += 1
            con.execute("insert into entries values (?,?,?,?,?,?)",
                        [nid, DATE, nord, summary, content, now])
        con.commit()
        print("inserted", len(ENTRIES), "ids", nid - len(ENTRIES) + 1, "-", nid)
        print(con.execute("select count(*) from entries").fetchone())
    finally:
        con.close()


if __name__ == "__main__":
    main()
