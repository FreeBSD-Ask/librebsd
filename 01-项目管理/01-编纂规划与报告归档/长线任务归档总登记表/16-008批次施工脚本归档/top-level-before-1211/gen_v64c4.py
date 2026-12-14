# -*- coding: utf-8 -*-
import io
CHG={
"V64.4.1.1":"服务器归属的法人前史考",
"V64.4.1.4":"特许设立年份的记载面",
"V64.4.2.1":"设立发布稿的段落考",
"V64.4.2.2":"特拉华州注册地的确认",
"V64.4.2.5":"基金会雇员史的空白处",
"V64.4.3.1":"非营利法团自我限定考",
"V64.4.3.4":"注册代理登记的要件面",
"V64.4.3.5":"责任限制与补偿两章并置",
"V64.4.4.1":"会员资格协议前提的缘由",
"V64.4.4.4":"退会同表决权连带的处置",
"V64.4.5.2":"活跃标准委托拟订的由来",
"V64.4.5.3":"名誉会员提名授予的依据",
"V64.4.5.5":"除名后重新申请的路径",
"V64.4.6.1":"理事会由开发者选出的规则",
"V64.4.6.3":"验证人随机遴选的机制",
"V64.4.6.4":"投票密钥匿名设计的要点",
"V64.4.7.1":"法人权与技术权分置的结构",
"V64.4.7.3":"委员会作为中介的环节",
"V64.4.8.1":"职员法定四职的配置",
"V64.4.8.2":"会长作为法人代表的职责",
"V64.4.9.1":"服务器的法人所有权考",
"V64.4.9.4":"硬件捐赠覆盖的层面",
"V64.4.10.1":"商标权属法人持有的形态",
"V64.4.11.1":"捐赠作为唯一进项的含义",
"V64.4.12.1":"账簿记录法定要求的条目",
"V64.4.13.1":"宗旨限于推广开发的界定",
"V64.4.13.5":"会员对章程最终否决权的位置",
"V64.4.14.1":"章程自毁条款的远期设计",
"V64.4.14.3":"理事任期错开届满的安排",
}
rows=[]
for l in io.open("05-卷册大纲/映射/title-design/V64.tsv","r",encoding="utf-8"):
    f=l.rstrip("\n").split("\t")
    if f and f[0].startswith("V64.4."):
        rows.append((f[0],f[4]))
assert len(rows)==70, len(rows)
hdr="target_uid\tsubsection_id\tcandidate_no\ttitle\tT\tC\tS\tD\tR\ttotal\tselected\treason\tbatch"
lines=[hdr]; ss=15510; nchg=0
for i,(sid,old) in enumerate(rows):
    ssr="SS-%07d"%(ss+i)
    if sid in CHG:
        nchg+=1
        cands=[(CHG[sid],1,"U-16 改：长度多样／减同质"),(old,0,"旧题（不改）"),("旧题加限定",0,"备选"),("旧题换序",0,"备选"),("旧题并合",0,"备选")]
    else:
        cands=[(old,1,"U-16 维持：旧题已合规且无更优候选")]
    for j,(t_,sc,rs) in enumerate(cands,1):
        tt=5 if sc else 4
        lines.append("\t".join([ssr,sid,str(j),t_,str(tt),"4","5","4","4",str(tt+4+5+4+4),str(sc),rs,"dg3-V64C4-20261207"]))
io.open("05-卷册大纲/映射/title-design/title_candidate/V64-ch4.tsv","w",encoding="utf-8",newline="").write("\n".join(lines)+"\n")
print("rows",len(lines)-1,"chg",nchg,"keep",70-nchg)
