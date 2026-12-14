"""fill_link_g8 与树内块序一致性校验（只读）。

对每组库 fill_link_g8 的每行：经 targets.tsv 找 target_uid 对应小节 .md，
按文件内块序（ROW/DOC/VIDEO 合计，1 起）解析每块的 claim_id，与记录比对。
"""

import glob
import io
import os
import re

import duckdb

ROOT = "05-卷册大纲"
G8 = "04-现代研究文献/historical_claims_audit_g8.duckdb"
TARGETS = "05-卷册大纲/映射/targets.tsv"


def main():
    tmap = {}
    for line in io.open(TARGETS, encoding="utf-8").read().split("\n")[1:]:
        f = line.split("\t")
        if len(f) >= 6 and f[1] == "subsec":
            tmap[f[0]] = "V" + f[3].zfill(2) + "." + f[4] + "." + f[5].split(".")[1] + "." + f[5].split(".")[2]
    con = duckdb.connect(G8, read_only=True)
    rows = con.execute("SELECT claim_id, target_uid, block_no, batch FROM fill_link_g8 ORDER BY target_uid, block_no").fetchall()
    con.close()

    # 预扫描全部小节文件：subid -> [(pos, claim_id)]
    cache = {}
    for d, _, fs in os.walk(os.path.join(ROOT, "")):
        for fn in fs:
            if not fn.endswith(".md"):
                continue
            m = re.match(r"(\d+)\.(\d+)\.(\d+)-", fn)
            if not m:
                continue
            # 卷号须从父路径取
            volm = re.search(r"第(\d+)卷-", d)
            if not volm:
                continue
            subid = f"V{volm.group(1).zfill(2)}.{m.group(1)}.{m.group(2)}.{m.group(3)}"
            s = io.open(os.path.join(d, fn), encoding="utf-8").read()
            blocks = re.findall(r"<!-- (?:ROW_MINE|DOC_MINE|VIDEO_MINE): [^>]+ -->\n[^\n]*claim\.([A-Za-z0-9_-]+)", s)
            cache[subid] = [(i, cid) for i, cid in enumerate(blocks, 1)]

    bad = 0
    for cid, tuid, bno, batch in rows:
        subid = tmap.get(tuid)
        blocks = cache.get(subid)
        if blocks is None:
            print("NO_FILE", cid, tuid, subid, bno)
            bad += 1
            continue
        pos = {c: p for p, c in blocks}
        real = pos.get(cid)
        if real != bno:
            print("MISMATCH", cid, tuid, "recorded", bno, "file", real, batch)
            bad += 1
    print("rows", len(rows), "bad", bad)


if __name__ == "__main__":
    main()
