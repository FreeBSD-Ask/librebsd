# -*- coding: utf-8 -*-
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.5-2017 年 4 月 3 日的退出声明及其理由/11.5.2-退出声明的两条理由.md"
s=open(p,encoding="utf-8").read()
old="是**两条并存的账**"
new="是 **两条并存的账**"
if old in s:
    s=s.replace(old,new); open(p,"w",encoding="utf-8",newline="\n").write(s); print("fixed: 是** -> 是 **")
else:
    print("pattern not found")
