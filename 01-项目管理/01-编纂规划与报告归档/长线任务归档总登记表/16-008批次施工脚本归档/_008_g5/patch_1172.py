# -*- coding: utf-8 -*-
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.7-与 FreeBSD、NetBSD 参与形态的差异/11.7.2-组织身份的差异内容.md"
s=open(p,encoding="utf-8").read()
n=s.count("\u300c")+s.count("\u300d")+s.count("\u300e")+s.count("\u300f")
if n:
    s=s.replace("\u300c","\u201c").replace("\u300d","\u201d").replace("\u300e","\u2018").replace("\u300f","\u2019")
    print("直角 fixed:",n)
anchor="须守的限度：本节的"
add=('还可补一层：身份差异也落到"档案记在谁名下"这一实操层面。三方参与史要复原，各查各的账——FreeBSD 的参与记录挂在 freebsd.org 的项目页下（以项目为主语），NetBSD／OpenBSD 的则分别挂在各自基金会的 activities 页或组织名下（以法人为记账单位）。查档者若不知这一身份差别，拿"A 项目的查法"去查"B 基金会"的档案，就会在错误的路径上空手而归。本节辨身份，一半是史学上的厘清，一半是给后来查档者指路：先认名义，再找账本。\n\n'
'另须辨一个易混点："基金会出面"不等于"项目无权"。OpenBSD 以基金会名义参赛（本节所论），但成果采纳仍归项目自决（11.6.2 所论）——名义与权限是两回事。名义上是基金会在前台报名，权限上却是项目在后场定夺。把"谁报名"与"谁拍板"分开看，才不会把"基金会代管"误读成"基金会包办"。FreeBSD 项目本体参赛，看似"名义与权限合一"，实则其内部同样有项目核心团队与技术决策之分，只是那一层不在 GSoC 参与的名义里外显罢了。\n\n')
if "记在谁名下" not in s:
    s=s.replace(anchor, add+anchor, 1)
if not s.endswith("\n\n"): s=s.rstrip("\n")+"\n\n"
open(p,"w",encoding="utf-8",newline="\n").write(s)
print("done")
