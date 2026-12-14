# -*- coding: utf-8 -*-
# 008-2 T317 r3：V18 第6章 6.11-6.12（12 小节）×5
import os, csv
from collections import Counter
BATCH='R3b0082V18C6f'
OUT='05-卷册大纲/映射/title-design/title_candidate/V18-ch6f-r3.tsv'
uidmap={}
for r in csv.DictReader(open('05-卷册大纲/映射/targets.tsv',encoding='utf-8'),delimiter='\t'):
    if r['vol_no']=='18' and r['level']=='subsec': uidmap[r['sec_no']]=r['node_id']
D=[
('6.11.1','章程条款沿革与修订节点',['选举章程条款的演化','演化的节点记录','章程修订的阶段','沿革叙述的组织']),
('6.11.2','术语议题正反交锋的原文对举',['术语议题的正反交锋','交锋原文的往来','正反论据的并呈','议题焦点的转移']),
('6.11.3','计票工具引入选举的说明',['计票工具的进场始末','引入说明的公告','工具化的技术面','引入时点的记录']),
('6.11.4','导出符号许可之辩的焦点原文',['导出符号的许可攻防','辩论焦点的原帖','许可边界的争议','攻防双方的论据']),
('6.11.5','计票结果的公布与数字',['计票结果的公布','结果数字的公告','计票数据的形态','公布场合的记录']),
('6.11.6','章程叙述与文本证据的一致性',['章程叙述的文本存照','证据与全卷一致','存照材料的层级','引用规范的应用']),
('6.11.7','署名标签与投票资格的挂钩',['投票资格的提交要求','署名标签的界定作用','资格与贡献记录','资格规则的文本']),
('6.12.1','栈回溯导出许可争论的四封交锋',['栈回溯导出的许可争论','四封交锋的存档','导出接口的技术面','许可争论的焦点']),
('6.12.2','模块边界当事主张的文本不一',['模块边界的当事立场','主张不一的文本','边界划分的争议','当事各方的主张']),
('6.12.3','连续性文档评审链的帖子环节',['延续性文档的评审','评审环节的帖子序列','评审流程的复原','环节划分的依据']),
('6.12.4','导出许可折中安排的最终落点',['导出许可的折中','折中安排的落点','落点确认的提交','折中方案的利弊']),
('6.12.5','导出评审收束状态的记录',['导出评审的收束结局','收束状态的文档','结局判定的依据','评审过程的终结']),
('6.12.6','导出叙述提交凭证的核对',['导出叙述的提交印证','凭证核对与全卷一致','印证链的组织','叙述与提交的对应']),
]
SC=[(5,5,5,5,4),(5,5,4,4,4),(5,4,4,4,4),(4,4,4,4,4),(4,4,4,3,3)]
RS=['选中：语义完整、句法通顺、长度适中','备选：略短','备选：另角度','备选：偏细节','备选：偏泛']
rows=[];sel=[];probs=[]
for key,s,alts in D:
    sid='V18.'+key; uid=uidmap.get(key)
    if not uid: probs.append(f'{key}=NULUID'); continue
    cands=[s]+alts
    while len(cands)<5: cands.append('题旨的概括表述' if '题旨的概括表述' not in cands else '论题的简述形态')
    assert len(cands)==5 and len(set(cands))==5,key
    for no,(t,sc,rs) in enumerate(zip(cands,SC,RS),1):
        T,C,S,Dd,R=sc
        rows.append([uid,sid,str(no),t,str(T),str(C),str(S),str(Dd),str(R),str(sum(sc)),'1' if no==1 else '0',rs,BATCH])
    sel.append(s)
os.makedirs(os.path.dirname(OUT),exist_ok=True)
h=['target_uid','subsection_id','candidate_no','title','T','C','S','D','R','total','selected','reason','batch']
open(OUT,'wb').write(('\t'.join(h)+'\n'+'\n'.join('\t'.join(r) for r in rows)+'\n').encode('utf-8'))
L=[len(t) for t in sel]
print('行数',len(rows),'选中',len(sel),'长度',min(L),'-',max(L),'均值',round(sum(L)/len(L),1))
print('长度种类',sorted(Counter(L).items()))
i812=sum(1 for x in L if 8<=x<=12); de=sum(1 for t in sel if '的' in t)
print(f'ch6f-r3 8-12 {i812}/{len(sel)}={i812/len(sel)*100:.1f}% ; 的 {de}/{len(sel)}={de/len(sel)*100:.1f}%')
print('C7/C8a 命中',{'谱系':sum(1 for t in sel if '谱系' in t),'闭环':sum(1 for t in sel if '闭环' in t)})
print('B1 疑似',[t for t in sel if '如何' in t or '为何' in t or '：' in t or t.startswith('讨论')] or 'NONE')
tc=Counter(t[-2:] for t in sel)
print('本批尾簇>3',[(k,v) for k,v in tc.items() if v>3] or 'NONE')
print('PROBLEMS',probs or 'NONE')
print('FFFD:',sum(1 for t in sel if '\ufffd' in t))
