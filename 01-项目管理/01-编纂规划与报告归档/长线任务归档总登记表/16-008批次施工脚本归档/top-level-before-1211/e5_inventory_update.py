import io

INV = r"01-项目管理/01-编纂规划与报告归档/python-db-inventory-20261130.tsv"
TOOL = "00-编纂规则与格式规范/01-规则/脚本与命令/"

exempt_reasons = {
    "bsdnow_igpu_transcribe.py": "exempt:播客音频转录线专属驱动，删除断线；DB访问经CLI或登记豁免",
    "git_update_duckdb_20260818.py": "exempt:git增量更新线专属驱动，删除断线",
    "mail2d_batch_dump.py": "exempt:邮件线通用批dump工具，非每批门禁",
    "mail2d_merge_cand.py": "exempt:邮件线候选分件合并器，非每批门禁",
    "mail2d_run_batch.py": "exempt:邮件线单批运行器，线内参数化工具",
    "oaa_fetch.py": "exempt:OAA线素材审计·块提取工具（只读）",
    "oaa_verify.py": "exempt:OAA线后验门禁，线内每批收尾",
    "outline_writer.py": "exempt:入纲写入器唯一实现（ADR-0010），线专属，删除断线",
    "task82_s1_crosscheck.py": "exempt:Task8.2 G1-S1交叉复核，线专属",
    "tuhs_wiki_crawl.py": "exempt:TUHS Wiki抓取线专属，115KB复杂管线",
    "verify_tuhs_wiki.py": "exempt:TUHS Wiki验证线专属，85KB复杂管线",
    "verify_tuhs_wiki_sql.py": "exempt:TUHS Wiki独立SQL复核线专属，60KB",
}

lines = io.open(INV, encoding="utf-8").read().split("\n")
header = lines[0]
rows = [l for l in lines[1:] if l]

new_rows = []
seen = set()
for r in rows:
    parts = r.split("\t")
    path = parts[0]
    seen.add(path)
    name = path.split("/")[-1]
    if name in exempt_reasons:
        parts[6] = "exempt"
        parts[7] = exempt_reasons[name]
        r = "\t".join(parts)
    new_rows.append(r)

# add mail_core_build.py if missing
mcb = TOOL + "mail_core_build.py"
if mcb not in seen:
    new_rows.append("\t".join([
        mcb, "fixed_script", "12.6", "Y", "Y", "P2", "exempt",
        "ADR-0026 邮件派生链唯一写者（E-1升固定脚本）",
        "mail_core_build.py —— E-1 方案C邮件族派生链唯一写者（Parquet→core，可重跑）",
    ]))

out = header + "\n" + "\n".join(new_rows) + "\n"
io.open(INV, "w", encoding="utf-8", newline="\n").write(out)
print("rows:", len(new_rows))
print("exempt:", sum(1 for r in new_rows if "\texempt\t" in r or r.split("\t")[6] == "exempt"))
