# -*- coding: utf-8 -*-
import re
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.6-免责声明的制度语境与项目自决边界/11.6.4-经费条件的成文边界.md"
s=open(p,encoding="utf-8").read()
# 修掉 "**xxx **" 形式（闭合前空格）-> "**xxx**"
s2=re.sub(r'\*\*([^\*\n]+?) \*\*', r'**\1**', s)
open(p,"w",encoding="utf-8",newline="\n").write(s2)
print("fixed closing-space occurrences")
