# -*- coding: utf-8 -*-
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.5-2017 年 4 月 3 日的退出声明及其理由/11.5.3-声明点名的两名承办者.md"
s=open(p,encoding="utf-8").read()
old="而是把退出从抽象理由落到具体承担者的那一环。"
add=('点到人，退出的叙述才算落了地——不是"某组织悄然淡出"，而是"两名为这件事耗了两年的承办者，明确表示不再继续"。这也正是本节从发表日、两条理由之后，还要单列一节专门点点名的原因所在。')
if "点到人，退出的叙述才算落了地" not in s:
    s=s.replace(old, old+add, 1)
if not s.endswith("\n\n"): s=s.rstrip("\n")+"\n\n"
open(p,"w",encoding="utf-8",newline="\n").write(s)
print("done")
