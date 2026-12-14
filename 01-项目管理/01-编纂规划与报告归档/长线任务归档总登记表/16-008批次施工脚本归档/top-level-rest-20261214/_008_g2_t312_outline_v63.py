# -*- coding: utf-8 -*-
# 008-2 T312：outline.txt 第六十三卷块内 275 个小节题同步 V63.tsv（保留 @@ 注）
import re
ROOT='05-卷册大纲'
tmap={}
for ln in open(ROOT+'/映射/title-design/V63.tsv',encoding='utf-8').read().split('\n')[1:]:
    if not ln: continue
    f=ln.split('\t'); tmap['V63.'+f[0].split('.',1)[1]]=f[4]
p=ROOT+'/目录/data/outline.txt'
lines=open(p,'rb').read().decode('utf-8').split('\n')
start=next(i for i,l in enumerate(lines) if l.startswith('# 第六十三卷'))
end=next(i for i in range(start+1,len(lines)) if re.match(r'^# 第.+卷', lines[i]))
pat=re.compile(r'^(  - )(\d+\.\d+\.\d+) (.*)$')
n=0
for i in range(start,end):
    m=pat.match(lines[i])
    if not m: continue
    num=m.group(2); rest=m.group(3)
    tail=''
    if '@@' in rest:
        rest,tail=rest.split('@@',1); tail='@@'+tail
    sid='V63.'+num
    if sid in tmap and rest!=tmap[sid]:
        lines[i]=m.group(1)+num+' '+tmap[sid]+tail; n+=1
open(p,'wb').write(('\n'.join(lines)).encode('utf-8'))
print('outline 同步',n,'行；块',start,'-',end)
