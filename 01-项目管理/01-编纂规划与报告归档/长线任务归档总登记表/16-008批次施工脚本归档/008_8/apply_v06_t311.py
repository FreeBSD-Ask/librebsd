"""V06 T311 落账：把 title_candidate/V06-ch{1,2}.tsv 的选中题写回 title-design/V06.tsv。

只改 title 列（第 5 列），其余字段逐字保留；写盘 UTF-8 无 BOM、LF。
"""

import csv
import io

VOL = "05-卷册大纲/映射/title-design/V06.tsv"
CANDS = [
    "05-卷册大纲/映射/title-design/title_candidate/V06-ch1.tsv",
    "05-卷册大纲/映射/title-design/title_candidate/V06-ch2.tsv",
]


def main():
    sel = {}
    for f in CANDS:
        with open(f, encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                if r["selected"] == "1":
                    sel[r["subsection_id"]] = r["title"]
    lines = io.open(VOL, encoding="utf-8").read().split("\n")
    header = lines[0].split("\t")
    assert header[4] == "title", header
    changed = kept = 0
    out = [lines[0]]
    for line in lines[1:]:
        if not line.strip():
            out.append(line)
            continue
        f = line.split("\t")
        new = sel.get(f[0])
        if new is not None and new != f[4]:
            f[4] = new
            changed += 1
        elif new is not None:
            kept += 1
        out.append("\t".join(f))
    io.open(VOL, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("selected", len(sel), "changed", changed, "kept", kept)


if __name__ == "__main__":
    main()
