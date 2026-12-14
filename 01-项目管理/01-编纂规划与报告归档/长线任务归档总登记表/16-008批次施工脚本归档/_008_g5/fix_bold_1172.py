# -*- coding: utf-8 -*-
import re
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.7-与 FreeBSD、NetBSD 参与形态的差异/11.7.2-组织身份的差异内容.md"
s=open(p,encoding="utf-8").read()
# 仅左侧：CJK 后直接 ** -> CJK + 空格 + ** （不作为词首的右边界）
s2=re.sub(r'([\u4e00-\u9fff])\*\*([^\s\*])', r'\1 **\2', s)
open(p,"w",encoding="utf-8",newline="\n").write(s2)
print("left-space fixed")
