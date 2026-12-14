# -*- coding: utf-8 -*-
# 008-2 T312：树内小节文件按新题改名（git mv），保留 M.N.P 前缀；用法: script vol(如 27) [--apply]
import csv, glob, os, subprocess, sys
VOLN=sys.argv[1]; APPLY='--apply' in sys.argv
ROOT='05-卷册大纲'
VOL=[d for d in os.listdir(ROOT) if d.startswith('第%s卷-'%VOLN)][0]
BASE=os.path.join(ROOT,VOL)
BAD={'/':'／','\\':'＼',':':'：','*':'＊','?':'？','"':'＂','<':'＜','>':'＞','|':'｜'}
def san(t):
    for a,b in BAD.items(): t=t.replace(a,b)
    return t.strip().rstrip('.')
ren=[]; miss=[]; coll=[]
for ln in open(ROOT+'/映射/title-design/V%s.tsv'%VOLN,encoding='utf-8').read().split('\n')[1:]:
    if not ln: continue
    f=ln.split('\t'); sid,title=f[0],f[4]
    num=sid.split('.',1)[1]
    hits=[x for x in glob.glob(os.path.join(BASE,'**',num+'-*.md'),recursive=True) if os.path.basename(x).startswith(num+'-')]
    if len(hits)!=1: miss.append((sid,len(hits))); continue
    old=hits[0]
    new=os.path.join(os.path.dirname(old),num+'-'+san(title)+'.md')
    if os.path.normcase(old)==os.path.normcase(new): continue
    if os.path.exists(new): coll.append((old,new)); continue
    ren.append((old,new))
print('待改名',len(ren),'缺',len(miss),'碰撞',len(coll))
if miss: print('MISS',miss[:5])
if coll: print('COLL',coll[:3])
if APPLY:
    for old,new in ren:
        subprocess.run(['git','mv','--',old,new],check=True)
    print('renamed',len(ren))
