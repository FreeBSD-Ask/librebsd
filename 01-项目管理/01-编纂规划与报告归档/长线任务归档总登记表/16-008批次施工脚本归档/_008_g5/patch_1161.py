# -*- coding: utf-8 -*-
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.6-免责声明的制度语境与项目自决边界/11.6.1-免责声明的发布语境.md"
s=open(p,encoding="utf-8").read()
# 1) 修 block0：去前缀省略号
s=s.replace("> …It just doesn't have the benefit for","> It just doesn't have the benefit for")
# 2) 直角弯化
n=s.count("\u300c")+s.count("\u300d")+s.count("\u300e")+s.count("\u300f")
if n:
    s=s.replace("\u300c","\u201c").replace("\u300d","\u201d").replace("\u300e","\u2018").replace("\u300f","\u2019")
    print("直角 fixed:",n)
# 3) 补段（在“所以本节的分工是”前）
anchor="所以本节的分工是："
add=('还应补一层常被忽略的语境：openbsd-misc 这个场子本身。它是开放的技术讨论列表，不是官方公告渠道；在这里发"不再参与"的决定，等于是借一个半公开的公共论坛传递组织消息。这带来一个后果——该表态的"官方性"是打折的：它不同于官网公告或新闻稿，其权威来自说话人的承办者身份，而非发布渠道的官方属性。正因如此，判断这条声明的效力，不能只看渠道（列表非官方），更要看说话人身份与有无免责（承办者、无个人免责）——三者合起来，才定得住"这是组织表态"而非"个人在公共论坛发牢骚"。\n\n')
if "openbsd-misc 这个场子本身" not in s:
    s=s.replace(anchor, add+anchor, 1)
if not s.endswith("\n\n"): s=s.rstrip("\n")+"\n\n"
open(p,"w",encoding="utf-8",newline="\n").write(s)
print("done")
