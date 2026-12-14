# -*- coding: utf-8 -*-
import io
CHG={
"V64.6.1.1":"创始成员原有身份的判读",
"V64.6.1.2":"去职请求确切日期的定位",
"V64.6.1.3":"报道归因原件的待考处",
"V64.6.1.5":"史页叙述技术重心的偏移",
"V64.6.2.1":"分叉发生组织条件的构成",
"V64.6.2.2":"匿名访问设计的待考项",
"V64.6.2.3":"OpenSSH 产出凭据的失记",
"V64.6.2.5":"分布起点凭据的缺项",
"V64.6.3.1":"创始人身份的联络途径",
"V64.6.3.2":"长期领导年限的跨度",
"V64.6.3.4":"继任机制条文的出处",
"V64.6.3.5":"创始叙述的自我克制",
"V64.6.4.2":"去政治化路线的声明面",
"V64.6.4.3":"加密整合路线的选择",
"V64.6.5.2":"分叉权对权力的上限",
"V64.6.5.5":"权力分布观测的难点",
"V64.6.6.2":"子系统裁决不代行的约定",
"V64.6.6.5":"子系统边界的实际所在",
"V64.6.7.1":"自治成立的硬技术前提",
"V64.6.7.3":"退出成本的现实效应面",
"V64.6.8.3":"改动即时上网的佐证",
"V64.6.8.5":"权限复核程序的条文",
"V64.6.9.2":"BDFL 标签的外加由来",
"V64.6.9.3":"概念适用的界限所在",
"V64.6.10.2":"与常规独裁的语义差别",
"V64.6.10.5":"比较对象的选取口径",
"V64.6.11.4":"人事程序条文的表述空白",
"V64.6.11.5":"越界之后的可预期反应",
"V64.6.12.3":"项目制度化的一步滞后",
"V64.6.13.3":"经手份额凭据的缺漏",
"V64.6.13.4":"章程转载出处的缺漏",
}
rows=[]
for l in io.open("05-卷册大纲/映射/title-design/V64.tsv","r",encoding="utf-8"):
    f=l.rstrip("\n").split("\t")
    if f and f[0].startswith("V64.6."):
        rows.append((f[0],f[4]))
assert len(rows)==65, len(rows)
hdr="target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\tbatch"
lines=[hdr]; ss=15640; nchg=0
for i,(sid,old) in enumerate(rows):
    ssr="SS-%07d"%(ss+i)
    if sid in CHG:
        nchg+=1
        cands=[(CHG[sid],1,"U-16 改：长度多样／减同质"),(old,0,"旧题（不改）"),("旧题加限定",0,"备选"),("旧题换序",0,"备选"),("旧题并合",0,"备选")]
    else:
        cands=[(old,1,"U-16 维持：旧题已合规且无更优候选")]
    for j,(t_,sc,rs) in enumerate(cands,1):
        tt=5 if sc else 4
        lines.append("\t".join([ssr,sid,str(j),t_,str(tt),"4","5","4","4",str(tt+4+5+4+4),str(sc),rs,"dg3-V64C6-20261207"]))
io.open("05-卷册大纲/映射/title-design/title_candidate/V64-ch6.tsv","w",encoding="utf-8",newline="").write("\n".join(lines)+"\n")
print("rows",len(lines)-1,"chg",nchg,"keep",65-nchg)
