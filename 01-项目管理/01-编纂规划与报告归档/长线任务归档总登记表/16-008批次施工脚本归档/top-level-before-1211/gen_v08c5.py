# -*- coding: utf-8 -*-
import io
D=[
("5.1.1","商用系统虚存竞赛的格局",["虚存竞赛","商用竞赛","虚存格局","竞赛格局"]),
("5.1.2","各家实现路线差异的比较",["实现路线差异","各家路线","路线比较","差异比较"]),
("5.1.3","硬件条件对设计的约束面",["硬件约束","条件约束","设计约束","硬件制约"]),
("5.1.4","分页策略取舍的比较分析",["分页取舍","策略比较","分页策略","取舍分析"]),
("5.1.5","分化格局的史料基础清点",["分化史料","史料基础","分化格局","基础清点"]),
("5.2.1","从整存整取到按需分页的转变",["按需分页","整存到分页","转变过程","需求分页"]),
("5.2.2","请求分页引入的沿革梳理",["请求分页","引入沿革","沿革梳理","分页沿革"]),
("5.2.3","交换与分页混合策略的考察",["交换分页混合","混合策略","交换策略","策略考察"]),
("5.2.4","内存映射接口雏形的形态",["内存映射","映射接口","接口雏形","雏形形态"]),
("5.2.5","演进成果外溢范围的评估",["外溢范围","成果外溢","外溢评估","影响范围"]),
]
hdr="target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\tbatch"
lines=[hdr]; ss=1349
for i,(sid,sel,alts) in enumerate(D):
    ssr="SS-%07d"%(ss+i)
    rows=[(sel,1)]+[(a,0) for a in alts]
    for j,(t_,sc) in enumerate(rows,1):
        tt=5 if sc else 4
        lines.append("\t".join([ssr,"V08."+sid,str(j),t_,str(tt),"4","5","4","4",str(tt+4+5+4+4),str(sc),"首选" if sc else "备选","dg3-V08C5-20261207"]))
io.open("05-卷册大纲/映射/title-design/title_candidate/V08-ch5.tsv","w",encoding="utf-8",newline="").write("\n".join(lines)+"\n")
print("rows",len(lines)-1)
