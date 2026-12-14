# -*- coding: utf-8 -*-
import re
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.6-免责声明的制度语境与项目自决边界/11.6.4-经费条件的成文边界.md"
s=open(p,encoding="utf-8").read()
# 在所有 CJK 或标点后紧跟 ** 的位置插入空格（左侧缺空格）
before=s.count("**")
s2=re.sub(r'([\u4e00-\u9fff\u3000-\u303f]) \*\*','\\1 **',s)  # already fine
# 实际需处理无空格情形：CJK 字符后直接 ** 且后接非空格
s2=re.sub(r'([\u4e00-\u9fff]) \*\*', r'\1 **', s2)
# 左侧：CJK + '**' （无空格）
s2=re.sub(r'([\u4e00-\u9fff])\*\*', r'\1 **', s2)
# 右侧：'**' + CJK（无空格）—— 但版式允许？按门禁判据只查 left_missing_space 与 right
# 先只修左侧
open(p,"w",encoding="utf-8",newline="\n").write(s2)
print("processed")
