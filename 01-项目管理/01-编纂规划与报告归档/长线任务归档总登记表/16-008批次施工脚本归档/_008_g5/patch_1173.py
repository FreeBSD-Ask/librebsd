# -*- coding: utf-8 -*-
p="05-卷册大纲/第68卷-编程之夏：参与史、选拔机制与实习（2005–2026）/第11章-OpenBSD 的 GSoC 参与史（2014–2017）/11.7-与 FreeBSD、NetBSD 参与形态的差异/11.7.3-名额规模的差异幅度.md"
s=open(p,encoding="utf-8").read()
# 1) 去掉括号占位，改为正常叙述
s=s.replace("（见下方补证块，记首届 20 名学生）","据 FreeBSD Wiki 2005 年页记，"+"\u201c"+"20 students generously funded by Google"+"\u201d"+"（页内实列 19 名受资助者），首届即获二十名上下。")
# 2) 直角弯化
n=s.count("\u300c")+s.count("\u300d")+s.count("\u300e")+s.count("\u300f")
if n:
    s=s.replace("\u300c","\u201c").replace("\u300d","\u201d").replace("\u300e","\u2018").replace("\u300f","\u2019")
    print("直角 fixed:",n)
# 3) 补两段（在“须辨清名额”前）
anchor="须辨清名额的"
add=('这套名额幅度，还牵连到一个常被忽略的观察：名额的"下限"其实由 Google 的底线撑着。OpenBSD 两届各 5 名，这个 5 不是 OpenBSD 想要的规模，而是 Google 给一个"新参与、小体量"组织的基本配额——它足以让项目试水，却不足以形成规模效应。反观 FreeBSD 的 20 上下，是 Google 对"年年全勤、导师充足"的老组织的信任配额。故名额的绝对值虽有高低，其"基准线"却由主办方按组织成熟度设定；项目的意愿（想多接还是少接）只在基准线上下浮动，改不了基准本身。\n\n'
'由此还可看出名额与导师储备的耦合。名额再多，若无足够导师一对一指导，也接不下来；名额再少，若导师充裕，也能把少数项目带出高质量。三者之中，FreeBSD 导师池最大，故能承接 20 上下的名额；NetBSD 次之，9 席尚可消化；OpenBSD 两届皆 5 名、承办者仅两人（11.5.3 所记），规模最小亦与其承办力量相称。名额规模因此不只是"Google 给多少"，也是"项目能带多少"——分配的裁量权在 Google，承接的承载力在项目，两者相遇，才有最终的名额数。\n\n')
if "名额幅度，还牵连" not in s:
    s=s.replace(anchor, add+anchor, 1)
if not s.endswith("\n\n"): s=s.rstrip("\n")+"\n\n"
open(p,"w",encoding="utf-8",newline="\n").write(s)
print("done")
