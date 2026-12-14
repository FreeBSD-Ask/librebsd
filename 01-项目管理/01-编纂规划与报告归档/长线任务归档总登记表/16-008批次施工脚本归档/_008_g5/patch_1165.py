# -*- coding: utf-8 -*-
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.6-免责声明的制度语境与项目自决边界/11.6.5-声明的效力条文所本.md"
s=open(p,encoding="utf-8").read()
# 1) 修 block0 为分行形式（匹配原文 'Submissions \n that'）
old="> means the criteria for grading Project Submissions that an Organization determines at its sole discretion"
new="> means the criteria for grading Project Submissions \n> that an Organization determines at its sole discretion."
if old in s:
    s=s.replace(old,new); print("block0 fixed to line form")
else:
    print("WARN old block not found")
# 2) 直角弯化
n=s.count("\u300c")+s.count("\u300d")+s.count("\u300e")+s.count("\u300f")
if n:
    s=s.replace("\u300c","\u201c").replace("\u300d","\u201d").replace("\u300e","\u2018").replace("\u300f","\u2019")
    print("直角 fixed:",n)
# 3) 补段（在“这里须作一处 0 信任订正”前）
anchor="这里须作一处 0 信任订正。"
add=('还有一层须辨清：效力条文与"自决"的关系是互相成全，而非互相对立。规则把裁量归组织，是"承认项目自决"；组织据此自决，又是"依规则行使"。若无规则这一层，组织的自决便只是惯例、缺乏成文凭据；若无组织的自决实践，规则里"裁量归组织"便只是一句空话。二者一虚一实：规则是纸面的授权，自决是落地的行使。理解这一点，就不会把"OpenBSD 说了算"与"Google 规则授权"看成矛盾——恰恰是规则授权、组织行使，才构成完整的效力链。\n\n')
if "效力条文与" not in s:
    s=s.replace(anchor, add+anchor, 1)
if not s.endswith("\n\n"): s=s.rstrip("\n")+"\n\n"
open(p,"w",encoding="utf-8",newline="\n").write(s)
print("done")
