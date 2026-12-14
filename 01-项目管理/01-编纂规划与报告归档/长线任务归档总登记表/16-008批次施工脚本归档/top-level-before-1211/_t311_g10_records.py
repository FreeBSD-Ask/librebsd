#!/usr/bin/env python3
"""T311 落账后给 8 份呈审件追加「落账记录」节（数据取自 _t311_g10_land_report.json）。"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WAVE = ROOT / "specs" / "008-claim-doubt-evidence-base" / "wave1"
APPLY = "--apply" in sys.argv

FIX_TXT = {
    "V14": "V14.1.4.5 两位维护者的分工→两人分工与运作",
    "V42": "V42.1.1.2 创立记录的四人名单→四人名单的记载；V42.1.5.1 早期提交者群体的名单→构成面的可见记录",
    "V61": ("V61.1.4.1 代码同源决定范围→同源决定的传播面；V61.1.5.1 三条独立入站路径→入站路径的独立性；"
            "V61.1.5.2 返回地址的覆盖路径→溢出后的代码跳转；V61.1.8.2 声誉维持的惯例→声誉机制的作用"),
}

report = json.loads((ROOT / "script" / "_t311_g10_land_report.json").read_text(encoding="utf-8"))
for v, r in report["vols"].items():
    p = WAVE / f"008-10-{v}第1章五候选全章.md"
    txt = p.read_text(encoding="utf-8")
    if "## 四、落账记录" in txt:
        print(f"{v} 已有落账记录，跳过")
        continue
    fix = FIX_TXT.get(v, "无")
    maint = "、".join(r["maint_ids"]) if r["maint_ids"] else "无"
    sec = f"""
## 四、落账记录（2026-12-07 T311 执行）

- `title-design/{v}.tsv`：全卷 {r['tsv_rows']} 行落 `status_pre008=final`（新增扩展列，整列填改前状态），本章 {r['replaced']} 题 `title` 落定（status=final 不变）。
- `approved/{v}.title.ok` 重签：`ledger_sha256={r['new_sha'][:16]}…`（全 64 位见文件），`approved_at=2026-12-07`。
- 树件：真改题 **{r['renamed']} 题**（文件 `git mv` ＋ H1 同批改）；**维持原题 {r['maintained']} 题**（复核判旧题最优，本条样本首候选即旧题，未更名）——维持清单：{maint}。样本方法自设“排除现任旧题”在此面未执行，已在任务书 U-16 披露交 008-12。
- C8b 尾簇订正：{fix}（预检超限→取行内既有候选换尾词，不新拟；订正后全卷尾簇零超限）。
- 门禁：第三十九件 47/47 PASS、第四十一件 PASS、第二十八／二十四件 0 违规、第三十七件 L1—L19 PASS、第三十八件 PASS、P2-11 PASS。
"""
    txt = txt.rstrip("\n") + "\n" + sec
    if APPLY:
        p.write_text(txt, encoding="utf-8", newline="\n")
    print(f"{v}: {'written' if APPLY else 'dry'} renamed={r['renamed']} maint={r['maintained']}")
