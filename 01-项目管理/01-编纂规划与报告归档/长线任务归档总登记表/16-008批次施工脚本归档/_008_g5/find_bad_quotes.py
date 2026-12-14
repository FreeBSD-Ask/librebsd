"""定位台账中的直角引号（U+300C/300D/300E/300F）并打印上下文。"""
BAD = ["\u300c", "\u300d", "\u300e", "\u300f"]
P = "01-项目管理/01-编纂规划与报告归档/008-5-卷域组台账-20261206.md"
for i, line in enumerate(open(P, encoding="utf-8"), 1):
    hit = [hex(ord(c)) for c in line if c in BAD]
    if hit:
        print(i, set(hit), "|", line.rstrip()[:160])
