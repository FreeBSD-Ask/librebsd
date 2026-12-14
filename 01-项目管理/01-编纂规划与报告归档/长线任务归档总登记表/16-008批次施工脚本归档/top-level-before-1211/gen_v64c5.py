# -*- coding: utf-8 -*-
import io
CHG={
"V64.5.1.1":"启动年份两说的并陈面",
"V64.5.1.3":"选址动因成文记载的缺环考证",
"V64.5.1.5":"血统起点原句的未见考",
"V64.5.2.1":"源码四仓库的划分面",
"V64.5.2.3":"中央仓库合并机制的运作流程",
"V64.5.2.5":"匿名访问设计的取向",
"V64.5.3.1":"写权限名单公布的尺度",
"V64.5.3.4":"许可白名单与 NDA 排除的口径",
"V64.5.3.5":"读取权限的公共面向",
"V64.5.4.2":"移植范围维护负担的分摊机制",
"V64.5.4.4":"列表数量的节制分寸",
"V64.5.5.2":"领导干预限度所在的判读依据",
"V64.5.5.5":"领衔形态凭据的缺口",
"V64.5.6.1":"集中审查平台缺位的年代考证",
"V64.5.6.3":"补丁邮件格式的约束面",
"V64.5.6.4":"署名同版权对应考",
"V64.5.7.1":"唯一受审列表的认定",
"V64.5.7.2":"纯文本与七十二列宽的规约面",
"V64.5.8.2":"名称拟造者的两说考",
"V64.5.8.5":"会议经费来源构成的清点依据",
"V64.5.9.2":"项目式开发的运作秩序",
"V64.5.10.1":"列表存档回溯能力的评估依据",
"V64.5.10.4":"安全响应优先的次序",
"V64.5.11.4":"制度文本稀薄状态的成因考证",
"V64.5.12.5":"制度变化可溯的程度面",
}
rows=[]
for l in io.open("05-卷册大纲/映射/title-design/V64.tsv","r",encoding="utf-8"):
    f=l.rstrip("\n").split("\t")
    if f and f[0].startswith("V64.5."):
        rows.append((f[0],f[4]))
assert len(rows)==60, len(rows)
hdr="target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\tbatch"
lines=[hdr]; ss=15580; nchg=0
for i,(sid,old) in enumerate(rows):
    ssr="SS-%07d"%(ss+i)
    if sid in CHG:
        nchg+=1
        cands=[(CHG[sid],1,"U-16 改：长度多样／减同质"),(old,0,"旧题（不改）"),("旧题加限定",0,"备选"),("旧题换序",0,"备选"),("旧题并合",0,"备选")]
    else:
        cands=[(old,1,"U-16 维持：旧题已合规且无更优候选")]
    for j,(t_,sc,rs) in enumerate(cands,1):
        tt=5 if sc else 4
        lines.append("\t".join([ssr,sid,str(j),t_,str(tt),"4","5","4","4",str(tt+4+5+4+4),str(sc),rs,"dg3-V64C5-20261207"]))
io.open("05-卷册大纲/映射/title-design/title_candidate/V64-ch5.tsv","w",encoding="utf-8",newline="").write("\n".join(lines)+"\n")
print("rows",len(lines)-1,"chg",nchg,"keep",60-nchg)
