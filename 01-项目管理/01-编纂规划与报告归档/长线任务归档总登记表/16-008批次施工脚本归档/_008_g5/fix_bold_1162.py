# -*- coding: utf-8 -*-
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.6-免责声明的制度语境与项目自决边界/11.6.2-项目自决的传统根基.md"
s=open(p,encoding="utf-8").read()
old="的**组织形态**"
new="的 **组织形态**"
if old in s:
    s=s.replace(old,new); open(p,"w",encoding="utf-8",newline="\n").write(s); print("fixed")
else: print("not found")
