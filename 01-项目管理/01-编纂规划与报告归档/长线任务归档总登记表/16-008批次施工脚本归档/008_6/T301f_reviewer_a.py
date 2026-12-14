# -*- coding: utf-8 -*-
"""008-6 · g6-b005 reviewer_a 判读落盘（b001 V02 38 条 + b002 V12 56 条）。
reviewer_a = 主会话独立判读（未参考子代理）；reviewer_b 待子代理产出后对照裁决。
格式：claim_id,T,E,A,F,P,L,五态,理由
"""
import csv

# b001（V02 加密出口管制主题，38 条；Q20=5T+5E+3A+3F+2P+2L）
B001 = """
CL-1-00393,5,5,5,4,4,4,NEEDS_COMPLETION,全文支撑不起诉/ITAR仍有效/寒蝉效应，L=4非一手档案
CL-17-00050,5,5,5,4,4,4,NEEDS_COMPLETION,全文精确支撑媒介悖论与Karn询问
CL-2-00253,5,5,5,4,4,4,NEEDS_COMPLETION,全文支撑时效/PGPFone/Bernstein诉讼
CL-2-00603,4,4,4,4,4,4,NEEDS_COMPLETION,整篇支撑400规范+Plugfest；"十余年缺席"待核
CL-21-00148,5,2,3,4,3,4,NEEDS_EVIDENCE,quote仅一句未证Bernstein/第一修正案
CL-RM-011293,5,4,4,4,4,5,QUALIFIED,邮件精确支撑经授权合法分发DES/Kerberos
CL-RM-018090,5,3,3,4,3,4,NEEDS_EVIDENCE,草案禁止性被支撑，记者/Helms/1984-11未证
CL-RM-019911,4,3,3,4,3,4,NEEDS_EVIDENCE,反隔离法被支撑，Salus署名与收束语未证
CL-RM-049109,4,3,3,4,4,5,NEEDS_EVIDENCE,Domestic软盘安装部分支撑，出口管制关联未证
CL-RM-070891,4,3,3,3,4,5,NEEDS_EVIDENCE,话题式claim无具体断言，quote仅讨论串
CL-RM-081028,4,4,4,4,4,5,QUALIFIED,quote精确支撑crypt结果差异源于出口管制
CL-RM-081743,4,4,3,4,4,5,NEEDS_COMPLETION,自认未提供新史实细节，无史实断言可核
CL-RM-095577,4,4,4,4,4,5,QUALIFIED,quote支撑自述律师检索未找到GPL判例
CL-RM-102314,4,4,4,4,4,5,QUALIFIED,quote精确支撑随机数生成器不受出口管制
CL-RM-194387,3,2,2,4,3,3,UNDECIDED,quote讲LibreSSL选型与libverify不符
CL-RM-334358,4,2,3,4,3,4,NEEDS_EVIDENCE,quote讲Schneier书非Zimmermann书
CL-RM-339062,4,4,4,4,4,5,QUALIFIED,DES/MD5部分精确支撑；SHA-1/Blowfish/IPsec未证
CL-RM-372251,4,4,4,4,4,5,QUALIFIED,EAR严苛被支撑；TSU/Red Hat细节未证
CL-RM-385791,4,4,4,4,4,5,QUALIFIED,quote精确支撑加拿大同限制
CL-RM-386015,4,4,4,4,4,5,QUALIFIED,quote精确支撑NO_PACKAGE改RESTRICTED
CL-RM-405718,4,2,2,4,3,4,NEEDS_EVIDENCE,quote讲政府限制非专利，与claim矛盾
CL-RM-406271,4,2,2,4,3,4,NEEDS_EVIDENCE,quote是提问非itojun回答
CL-RM-406276,4,3,3,4,3,4,NEEDS_EVIDENCE,quote引itojun邮件，Kennaway追问在截断外
CL-RM-410344,4,3,3,4,4,4,NEEDS_EVIDENCE,PR头支撑，PDFENCRYPT/依赖细节未证
CL-RM-425789,4,3,3,4,3,4,NEEDS_EVIDENCE,邮件头支撑，正文细节在截断外
CL-RM-435849,4,3,3,4,4,4,NEEDS_EVIDENCE,PR头支撑，SASL/开关细节未证
CL-RM-436222,4,3,3,4,4,5,NEEDS_EVIDENCE,出口管制理由被支撑，sada主张未证
CL-2-00162,5,5,5,4,4,4,NEEDS_COMPLETION,全文精确支撑22USC2778/大陪审团/归责原则
CL-RM-057816,4,2,2,4,3,4,NEEDS_EVIDENCE,quote是提问非Kurt Hoyt回答
CL-RM-080155,4,4,4,4,4,5,QUALIFIED,quote精确支撑出口管制覆盖crypt源码
CL-RM-104640,4,3,3,4,4,5,NEEDS_EVIDENCE,加拿大CD被支撑，2.4内容未证
CL-RM-334865,4,3,3,4,4,4,NEEDS_EVIDENCE,Sun争议被支撑，128位三重DES未证
CL-RM-405062,4,4,4,4,4,5,QUALIFIED,quote精确支撑转发itojun疑问
CL-RM-405063,4,4,4,4,4,5,QUALIFIED,quote精确支撑加密技术仍按军火管制
CL-RM-427949,4,3,3,4,4,4,NEEDS_EVIDENCE,PR头支撑，USA_RESIDENT门控未证
CL-RM-444257,4,2,2,4,3,4,NEEDS_EVIDENCE,quote是Dominic非Langer询问
CL-RM-444301,4,2,2,4,3,4,NEEDS_EVIDENCE,quote是提问非Ville解释
CL-RM-450883,4,3,3,4,4,4,NEEDS_EVIDENCE,PR头支撑，lsh细节未证
"""

# b002（V12；56 条，约 53 条为 joy 关键词误路由）
B002 = """
CL-RM-019748,3,4,4,4,4,5,NEEDS_COMPLETION,USENIX组织史与V12弱相关但非误路由
CL-RM-019793,3,4,4,4,4,5,NEEDS_COMPLETION,同上，禁售取消公告
CL-RM-022429,4,4,4,4,4,5,QUALIFIED,csh为Bill Joy 1978作品属V12；quote精确支撑缺陷
CL-RM-023008,2,3,3,4,3,4,REJECTED,1988 SUG大会与V12（1973-1981）无关
CL-RM-031046,2,3,3,4,3,4,REJECTED,4.4-lite 1990s与V12无关
CL-RM-032593,1,3,2,4,2,4,REJECTED,printf/ceil纯技术bug非BSD史
CL-RM-055551,5,4,4,4,4,4,NEEDS_COMPLETION,vi=visual确证属V12核心；L=4
CL-RM-068756,1,3,2,4,2,4,REJECTED,AlphaStation串口控制台误路由
CL-RM-071496,5,4,4,4,4,4,NEEDS_COMPLETION,vi/ex/Bill Joy确证属V12核心；L=4
CL-RM-132434,1,3,2,4,2,4,REJECTED,Adaptec 3950 SMP误路由
CL-RM-136658,1,3,2,4,2,4,REJECTED,Sun键盘type5误路由
CL-RM-141974,1,3,2,4,2,4,REJECTED,ixgbe补丁误路由（Joyner）
CL-RM-148862,1,3,2,4,2,4,REJECTED,Intel网卡钩子误路由（Joyner）
CL-RM-153541,1,3,2,4,2,4,REJECTED,joy(4)手册页误路由（joystick）
CL-RM-156239,1,3,2,4,2,4,REJECTED,pbulk构建误路由（Joyent）
CL-RM-166740,1,3,2,4,2,4,REJECTED,joy(4) ioctl误路由（joystick）
CL-RM-180045,1,3,2,4,2,4,REJECTED,VIA驱动误路由（Joybook）
CL-RM-182395,1,3,2,4,2,4,REJECTED,/dev/joy二进制兼容误路由（joystick）
CL-RM-182399,1,3,2,4,2,4,REJECTED,/dev/joy多键误路由
CL-RM-182410,1,3,2,4,2,4,REJECTED,/dev/joy双四按钮误路由
CL-RM-182419,1,3,2,4,2,4,REJECTED,/dev/joy多层引用误路由
CL-RM-182420,1,3,2,4,2,4,REJECTED,wscons wsjoy误路由
CL-RM-182425,1,3,2,4,2,4,REJECTED,ISA游戏杆误路由
CL-RM-219192,1,3,2,4,2,4,REJECTED,filter_list/BDPU误路由（Joyner）
CL-RM-240095,1,3,2,4,2,4,REJECTED,SunOS rc.d误路由（Joyent）
CL-RM-240975,1,3,2,4,2,4,REJECTED,pkgsrc-wip误路由（joyent）
CL-RM-272483,1,3,2,4,2,4,REJECTED,pkgsrc.joyent.com误路由
CL-RM-284539,1,3,2,4,2,4,REJECTED,ixl SR-IOV误路由（Joyner）
CL-RM-289151,1,3,2,4,2,4,REJECTED,iflib bug误路由
CL-RM-289715,1,3,2,4,2,4,REJECTED,e1000时间戳误路由
CL-RM-289899,1,3,2,4,2,4,REJECTED,i210/i350误路由
CL-RM-289913,1,3,2,4,2,4,REJECTED,maintainer-feedback误路由
CL-RM-296015,1,3,2,4,2,4,REJECTED,nlm/Joyent manta误路由
CL-RM-338324,1,3,2,4,2,4,REJECTED,halt风扇误路由（Joyner）
CL-RM-381046,1,3,2,4,2,4,REJECTED,popclient地址误路由
CL-RM-381049,1,3,2,4,2,4,REJECTED,内部邮件误路由
CL-RM-381050,1,3,2,4,2,4,REJECTED,sendmail M4误路由
CL-RM-381060,1,3,2,4,2,4,REJECTED,感谢信息误路由
CL-RM-384095,1,3,2,4,2,4,REJECTED,LKM卸载joy/qcam误路由
CL-RM-395709,1,3,2,4,2,4,REJECTED,wine端口误路由（DonJoy）
CL-RM-427176,1,3,2,4,2,4,REJECTED,xfce-common误路由（enjoy）
CL-RM-428307,1,3,2,4,2,4,REJECTED,mplayer误路由（mjoyner）
CL-RM-428546,1,3,2,4,2,4,REJECTED,gamepad joy误路由
CL-RM-428547,1,3,2,4,2,4,REJECTED,gamepad joy回复误路由
CL-RM-428548,1,3,2,4,2,4,REJECTED,gamepad joy回复误路由
CL-RM-428550,1,3,2,4,2,4,REJECTED,gamepad joy回复误路由
CL-RM-433824,1,3,2,4,2,4,REJECTED,webcamd JOYDEV误路由
CL-RM-439719,1,3,2,4,2,4,REJECTED,gimp-i18n误路由（Joyner）
CL-RM-441386,1,3,2,4,2,4,REJECTED,XFree86-aout误路由（Joyner）
CL-RM-447170,1,3,2,4,2,4,REJECTED,XFree Joystick误路由
CL-RM-477805,1,3,2,4,2,4,REJECTED,sdl12构建误路由
CL-RM-484678,1,3,2,4,2,4,REJECTED,joystick.h误路由
CL-RM-484682,1,3,2,4,2,4,REJECTED,joystick头补丁误路由
CL-21-00439,2,4,4,4,4,4,REJECTED,DDJ 2005 Guy Steele与V12无关
CL-RM-289368,1,3,2,4,2,4,REJECTED,epoch_drain_callbacks误路由
CL-RM-069099,1,3,2,4,2,4,REJECTED,Alpha panic转储误路由（D.Joyce）
"""

def load(s):
    out = []
    for ln in s.strip().splitlines():
        p = ln.split(",")
        assert len(p) == 9, (len(p), ln)
        out.append(p)
    return out

ra = {"b001": load(B001), "b002": load(B002)}
print("b001", len(ra["b001"]), "b002", len(ra["b002"]))

from collections import Counter
for k, v in ra.items():
    print(k, dict(Counter(r[7] for r in v)))

with open("script/008_6/g6b005_reviewer_a.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["batch", "claim_id", "T", "E", "A", "F", "P", "L", "verdict", "reason"])
    for k in ("b001", "b002"):
        for r in ra[k]:
            w.writerow([k, *r])
print("written script/008_6/g6b005_reviewer_a.csv")
