# 008-6 g6-b005 盲评材料（b002，56 条）

## 1. CL-RM-019748 | 卷 V12 | 章 0
claim: 教程与展览经理 Donnelly 释疑：展会禁售源于 IRS 对非营利地位的合规要求，并历数 Jim Joyce 先订展位再取消、暗示协会背书等手法——书店之争的官方口径
quote: <Perhaps someone from the Usenix office could explain why sales are not <permitted on the floor of the Usenix vendor exhibition.  I can think <of a number of reasons both pro and con, but am interested in why it <is not permitted at present. USENIX is a non-profit organization.  Selling on the Exhibit floor would compromise our non-profit status as far as the IRS is concerned.  That is

## 2. CL-RM-019793 | 卷 V12 | 章 0
claim: 协会教程与展览经理 Donnelly 宣布展会禁售令取消：法律顾问确认厂商在技术展览现场销售既不危及协会免税地位也不构成应税事件，未来展会将告知厂商限制解除，协会保留内容把关权——Jim Joyce 书店之争引发的禁售政策就此反转
quote: A couple of months ago there was quite a bit of  traffic  on the net concerning the rationale behind prohibiting sales on the exhibit floor at the USENIX Association's annual techni- cal exhibition.  Of particular interest was the inability of attendees to purchase books/periodicals from the  publishing companies   exhibiting   at  USENIX.   The  issue  has  been resolved.

## 3. CL-RM-022429 | 卷 V12 | 章 0
claim: Karl Puder 挖 csh 嵌套 if 扫描缺陷并嘲 Bill Joy 为何不用 Lex/Yacc 写 shell
quote: From: logic::puder  (Karl Puder DTN 225-4979) wivax!evans message of 29-Feb-1984 09:07:50, Re: re: csh question indicates that adding a space after the ifs below (s|if(|if (|g) will prevent the incorrect behavior.  My (possibly correct) explanation follows.       #! /bin/csh    {     set x=1        x=1;     if($x == 1) then       if(x == 1){      set y=2           y=2;     else        }else{

## 4. CL-RM-023008 | 卷 V12 | 章 0
claim: SUG 大会 LaCroute 透露 SPARC 新机与 S5r4 路标，Joy 论二进制兼容战 OSF 与 NeXT
quote: What follows are some of my impressions of the Sun Users Group meeting held at the Fountainbleau "resort" on Miami Beach between December 5 and 7, 1988.  Life is sure tough when one has to go such dreary places for a meeting...   Scott McNealy, Sun's President, said the DRAM shortage is incredibly bad for Sun (allocations are based on last year's sales, but Sun has doubled

## 5. CL-RM-031046 | 卷 V12 | 章 0
claim: Rob Robertson 建议请 Bill Joy 挑选 4.4-lite 该并入的位
quote: quite seriously I think that the best thing that could happen would be if    kirk mckusick or someone held in similar light by all concerned be the final    dictatorial arbiter. if one of the old csrg people could be persuaded to do    this thing....

## 6. CL-RM-032593 | 卷 V12 | 章 0
claim: Sanjoy Mukherjee 报告在 Sun 3/50 上编译运行含 ceil 的 printf 程序时最后一个参数输出为 1074266112 而非 5。
quote: main(argc,argv) int argc; char *argv[]; { a = atoi(argv[1]); b= atoi(argv[2]); c=atoi(argv[3]); d = ceil(((double)a)/((double)b)); g = a*b; printf("\n%d %d %d %d %d %d %d \n",a,b,c,d,d*c,g,ceil(((double)a)/((double)b))+g); }

## 7. CL-RM-055551 | 卷 V12 | 章 0
claim: Tom Tkacik 引 Bill Joy 1980 年 9 月 An Introduction to Display Editing with Vi 原文，证 vi 取 visual 之意
quote: In article <ED5tq3.337@fz.frmug.org>, ag@fz.frmug.org (Alexandre Golovanivsky) writes: >Don Heller (dheller@pop.jpl.nasa.gov) wrote: >> But see the O'Reilly book, Learnig the vi Editor.  On  >> page 1:  (vi is short for visual editor and is >> pronounced "vee-eye.") > >I believe "vi" is short for "Visual Interface" rather >than "Visual Editor". 

## 8. CL-RM-068756 | 卷 V12 | 章 0
claim: Dave Joyce 报告拆掉 VGA 卡改用串口控制台后，重开终端出现 Bad character 并落入调试器，ex0 报 uplistptr was 0
quote: I ran out of room in my AlphaStation, so I pulled out the PCI VGA card to make room for an Adaptec 2940UW. I set the console for serial and I run SecureCRT on my Windows NT Workstation.  Now, every time I reboot my NT box, when I run sCRT for my serial console, this is what I get:

## 9. CL-RM-071496 | 卷 V12 | 章 0
claim: David Wolfskill 指出 vi 并非最原始的编辑器：它由 Bill Joy 在加州大学伯克利分校写成，是 ex 的前端界面
quote: >Date: Tue, 16 Jun 1998 18:15:22 -0700 >From: Tim Gerchmez <fewtch@serv.net>  >>Unix is user friendly.  It's just not beginner friendly.  Quite.  It was, after all, (originally) written by its (original) users.  >Unix isn't a cult or a fraternity with rites of passage, is it?  I could

## 10. CL-RM-132434 | 卷 V12 | 章 0
claim: Joy Ganguly 报告 Adaptec 3950 与 SMP 内核并存时 SCSI 探测超时
quote: hi all,  i have a L440GX+  intel server motherboard running 2 P3. The motherboard has an on-board scsi controller aic7896 (ahc0, ahc1). Additionally i have added an "Adaptec 3950 scsi controller" board(ahc2, ahc3). When i boot an uniprocessor kernel everything works fine. However when i boot a

## 11. CL-RM-136658 | 卷 V12 | 章 0
claim: Steve Joynt 发现 Sun type6 键盘在 xorg.conf 中须按 type5 配置才可用
quote: I know have the keyboard working with the following:  Section "InputDevice"      Identifier  "Keyboard1"     Driver      "kbd"     Option      "XkbRules" "sun"     Option      "XkbModel" "type5"     Option      "XkbLayout" "us"     Option      "XkbGeometry" "sun(type5)" 

## 12. CL-RM-141974 | 卷 V12 | 章 0
claim: Eric Joyner 提交两版更新补丁，称 v2 核心补丁把 ether_ifdetach() 在 ixgbe_attach() 中提前，为新适配器支持做准备
quote: https://bugs.freebsd.org/bugzilla/show_bug.cgi?id=194234  --- Comment #6 from Eric Joyner <ricera10 at gmail.com> --- I've attached two updated patches, in svn diff format.  The shared code patch is just a more recent version of the previous one I

## 13. CL-RM-148862 | 卷 V12 | 章 0
claim: Eric Joyner 表示愿意为至少一款 Intel 网卡驱动加入钩子以配合后续方案
quote: Bump -- I'd be okay with adding hooks to at least one Intel ethernet driver for whatever comes out of this.  On Mon, Oct 19, 2015 at 1:47 AM Sepherosa Ziehau <sepherosa at gmail.com> wrote:  > On Fri, Oct 16, 2015 at 1:25 PM, Jim Thompson <jim at netgate.com> wrote: > > > > > >

## 14. CL-RM-153541 | 卷 V12 | 章 0
claim: Joerg Wunsch 指手册页版本标注混乱，joy(4) 称 2.1 实际是 2.0.5，此类错误在开发阶段普遍
quote: As Jordan K. Hubbard wrote: >  >  The man page for the joystick driver claims that it appeared in >  FreeBSD 2.1.  This should be changed to 2.0.5 to prevent confusion.  This is certainly not the only man page claiming 2.1.  Are we really

## 15. CL-RM-156239 | 卷 V12 | 章 0
claim: Jonathan Perkin 说明在 Joyent 用 pbulk 体系可在 11 小时内从零构建逾万包
quote: * On 2013-07-01 at 10:20 BST, John Marino wrote:    &gt; Or have I simply not found them?  Can somebody provide a technical  &gt; recommendation on which tool we should use for this, and which  &gt; instructions should be followed?   

## 16. CL-RM-166740 | 卷 V12 | 章 0
claim: Alan Kilian报告2.0-BUILT的joy(4)手册页ioctl参数有误
quote: >Number:         755 >Category:       docs >Synopsis:       man page joy(4) has incorrect ioctl() arguments >Confidential:   no >Severity:       non-critical >Priority:       low >Responsible:    freebsd-bugs >State:          open >Class:          doc-bug >Submitter-Id:   current-users

## 17. CL-RM-180045 | 卷 V12 | 章 0
claim: Intron 提供 VIA UniChrome Chrome9 官方驱动移植包,自述在 BENQ Joybook R41E 与 VIA pc-1 主板上可用
quote: Port:    http://ftp.intron.ac/tmp/xf86-video-via-linux.tar.gz  If the distfile cannot be downloaded from VIA's website, please download it from my server:       http://ftp.intron.ac/tmp/chrome9.83-242-sl10.1.tar.gz  This is official driver from VIA, originally for SuSE 10.1.

## 18. CL-RM-182395 | 卷 V12 | 章 0
claim: cgd 建议保留 /dev/joy 二进制兼容,通过新增 ioctl 切到更大结构体,新增成员放末尾并避免用旧结构体大小调用 uiomove
quote: At Wed, 17 Apr 2002 00:10:04 +0000 (UTC), "Jared D. McNeill" wrote:  > Would anybody horribly mind if I broke binary compatibility for  > applications that use /dev/joy*?  >   > I've added 4-button support to the analog joystick driver, but that 

## 19. CL-RM-182399 | 卷 V12 | 章 0
claim: feyrer 就 /dev/joy 线程回复，指出 X 的鼠标支持已需 5 键含双滚轮加三键共 7 按钮
quote: On Tue, 16 Apr 2002, Jared D. McNeill wrote:  > I've added 4-button support to the analog joystick driver, but that  > required adding two more items to struct joystick (for the two extra  > buttons).    Why just go to 4, not something like 16 or 32?   

## 20. CL-RM-182410 | 卷 V12 | 章 0
claim: mcneill 就 /dev/joy 线程回复，建议按连接摇杆数量在双与四按钮模式间切换
quote: On Wed, 17 Apr 2002, Jaromir Dolecek wrote:  > I was thinking about something like this too. However, is it  > possible to find out if you have two joysticks or one joystick  > with two axes and 4 buttons?    You could easily find out if one or two joysticks are connected. Force 2 

## 21. CL-RM-182419 | 卷 V12 | 章 0
claim: rosenkoetter 就 /dev/joy 线程回复，正文以多层引用块为主
quote: --Dxnq1zWXvFF0Q93v  Content-Type: text/plain; charset=us-ascii  Content-Disposition: inline  Content-Transfer-Encoding: quoted-printable    On Tue, Apr 16, 2002 at 09:09:45PM -0300, Jared D. McNeill wrote:  > Would anybody horribly mind if I broke binary compatibility for 

## 22. CL-RM-182420 | 卷 V12 | 章 0
claim: thorpej 提议在 wscons 新增自描述 wsjoy 设备,以 ioctl 暴露按钮与轴数,ISA、PCI 游戏杆及 Dreamcast 手柄作后端
quote: On Wed, Apr 17, 2002 at 10:32:25AM -0400, Perry E. Metzger wrote:     > I would suggest that you post a proposal for the new interface so that   > people can get an idea of whether they think it is one that will last   > without having to be rev'ed again. I'd also suggest checking what 

## 23. CL-RM-182425 | 卷 V12 | 章 0
claim: Jaromir 说明 ISA 游戏杆硬件接口本身仅支持两轴四键,而 USB 游戏杆的任意键轴由 uhid 驱动接管,不走 joy 4
quote: > If you're going to break binary compatibility, why not re-engineer  > it right and have a button struct and a linked list of them in the  > joystick struct rather than have to break binary compatibility every  > time someone decides they want to support devices with more buttons? 

## 24. CL-RM-219192 | 卷 V12 | 章 0
claim: Eric Joyner 建议贴出 filter_list，认为 BDPU 发往组播以太网地址
quote: https://bugs.freebsd.org/bugzilla/show_bug.cgi?id=224116  Eric Joyner <erj at freebsd.org> changed:             What    |Removed                     |Added ----------------------------------------------------------------------------

## 25. CL-RM-240095 | 卷 V12 | 章 0
claim: 说明 SunOS 不适合装 rc.d 且 Joyent 有 SMF 支持
quote: On 5. 6. 2012, at 15:27, Jeremy C. Reed wrote:    &gt; Is there any pkgsrc user who really doesn't want the scripts put into   &gt; place?    Why yes, non-BSD platforms like SunOS.    &gt; I am suggesting we set PKG_RCD_SCRIPTS is YES by default.    If you have to, please do so for *BSD only.   

## 26. CL-RM-240975 | 卷 V12 | 章 0
claim: wip 可用于旧分支至 2012Q4，需改动者另用 pkgsrc-joyent
quote: * On 2014-06-23 at 10:50 BST, Ottavio Caruso wrote:    &gt; Is therefore pkgsrc-wip branch-independent, or, due to its  &gt; inherently unstable and volatile nature, does it assume that you are  &gt; using the current branch?   

## 27. CL-RM-272483 | 卷 V12 | 章 0
claim: Troxel回复pkgsrc.joyent.com可用，并提示该地址可能迁移至pkgsrc.smartos.org，他自己未记住具体去向
quote: evil cRaftKnife &lt;evilcraftknife%gmail.com@localhost&gt; writes:    &gt; I've been trying for an hour now even via VPN. The web site is down and  &gt; can't update package lists.  &gt;  &gt; Is this normal?  &gt;  &gt; Perhaps I'm just an impatient bugger.    Works for me now.   

## 28. CL-RM-284539 | 卷 V12 | 章 0
claim: Intel 工程师 Eric Joyner 承认 ixl SR-IOV 恶意驱动检测事件始终无法定位根因 因内部项目无暇深入排查
quote: https://bugs.freebsd.org/bugzilla/show_bug.cgi?id=234073  --- Comment #12 from Eric Joyner <erj at freebsd.org> --- (In reply to Finn from comment #11) No, sorry. We haven't been able to pin down a root cause for the issue. We've

## 29. CL-RM-289151 | 卷 V12 | 章 0
claim: Eric Joyner 接手 iflib 在 kldunload 时触发 general protection fault panic 的 bug 240610，将其状态改为 In Progress 并表示稍后会把修复 MFC 回稳定分支再关闭该 bug
quote: https://bugs.freebsd.org/bugzilla/show_bug.cgi?id=240610  Eric Joyner <erj at freebsd.org> changed:             What    |Removed                     |Added ----------------------------------------------------------------------------              Status|Open                        |In Progress

## 30. CL-RM-289715 | 卷 V12 | 章 0
claim: Eric Joyner 指出 e1000 未必支持硬件时间戳并提出可代为向 Intel 问询
quote: Like Konstantin said, it might only be possible on some e1000 cards. Could you tell me which card you're using? If the device name shows up as igb, then it's likely it does support it.  That said, I'm not an expert on HW timestamping, so I'm not sure what

## 31. CL-RM-289899 | 卷 V12 | 章 0
claim: Eric Joyner 催 Jason 回答 Kubilay 的问题，以判定 i210 与 i350 vlanhwtag 修法能否合回 stable/12
quote: https://bugs.freebsd.org/bugzilla/show_bug.cgi?id=230996  Eric Joyner <erj at freebsd.org> changed:             What    |Removed                     |Added ----------------------------------------------------------------------------

## 32. CL-RM-289913 | 卷 V12 | 章 0
claim: Eric Joyner 为 Piotr 设置 maintainer-feedback+ 与三个 mfc 标志，称 stable/11 也有类似修复故加号
quote: https://bugs.freebsd.org/bugzilla/show_bug.cgi?id=221317  Eric Joyner <erj at freebsd.org> changed:             What    |Removed                     |Added ----------------------------------------------------------------------------

## 33. CL-RM-296015 | 卷 V12 | 章 0
claim: Mark Saad 认为 nlm 并非多数 NFS 场景的硬性要求，并提到 Joyent 的 manta 用 node.js 写了 NFS 服务器
quote: > On Sep 8, 2015, at 9:59 PM, Outback Dingo <outbackdingo at gmail.com> wrote: >  >  >  >> On Wed, Sep 9, 2015 at 11:31 AM, Mark Saad <nonesuch at longcount.org> wrote: >> All >>  What about leofs. It's in ports has  and s3 obj store and NFS support out of the box >>  >> 

## 34. CL-RM-338324 | 卷 V12 | 章 0
claim: Joyner 报告 halt 命令停机循环使风扇转速过高怀疑损坏硬件并建议加 sleep(1) 缓解
quote: I think this thing could break my fan if I left it running. The fan gets fast, really fast.  Sounds like it's running faster than it can handle.  This is using the halt command, during the message that say's, HALTED, PRESS ANY KEY TO REBOOT.  (not actual message) 

## 35. CL-RM-381046 | 卷 V12 | 章 0
claim: Gary Chrysler 报告 popclient 外发地址显示为内部网络地址 与 ISP 账户冲突 需要保留内部与外部的区分 落款 Enjoy Gary
quote: Frank Seltzer wrote: >  > On Sun, 4 Aug 1996, Chuck Robey wrote: >  > > I need to do something about getting my mail via pop, and I noticed that > > there's two pop ports in ports/mail, popclient and popper.  Could I get a > > recommendation on this, I don't want to have to become a mail expert to

## 36. CL-RM-381049 | 卷 V12 | 章 0
claim: Gary Chrysler 反问 And what happens to mail thats belongs internal 落款 Enjoy Gary
quote: Frank Seltzer wrote: >  > On Sun, 4 Aug 1996, Gary Chrysler wrote: >  > > How does outgoing mail get addressed, I tried this (not very hard) > > and my outgoing mail gave my address from my internal net, I need > > it to match my account with my ISP, As if I had sent it from my ISP. > 

## 37. CL-RM-381050 | 卷 V12 | 章 0
claim: Gary Chrysler 决定采用 sendmail M4 宏方案因需保持内部邮件留在内部外部邮件发出去 尚未细究 落款 Enjoy Gary
quote: Mark Murray wrote: >  > Gary Chrysler wrote: > > > It will prompt you for your password, query the mail server and drop all > > > your mail in your system mail folder. You can also run it from cron but > > > you must use -p <password> which will show up in a ps listing. You might

## 38. CL-RM-381060 | 卷 V12 | 章 0
claim: Gary Chrysler 感谢 for the info 之前提到用 mailer from 或 sendmail M4 宏方法 落款 Enjoy Gary
quote: Jonathan M. Bresler wrote: >  > Mark Murray wrote: > > > > Gary Chrysler wrote: > > > > It will prompt you for your password, query the mail server and drop all > > > > your mail in your system mail folder. You can also run it from cron but

## 39. CL-RM-384095 | 卷 V12 | 章 0
claim: Bruce Evans 断定 LKM 驱动卸载在所有情形都是坏的包括 joy 与 qcam 两个官方支持的字符设备
quote: >Please keep me up to date on the results of your LKM-related tests.  If >it turns out that there's a problem with unloading LKMs leaving occupied >but invalid devsw entries around we'd better fix it 8)  Er, AFAIK unloading LKM drivers is broken in all cases.  It certainly

## 40. CL-RM-395709 | 卷 V12 | 章 0
claim: DonJoy 报告新装好的 wine 端口运行起来有问题，并贴出 gdb 的输出结果以及所装系统的版本信息，供维护者排查定位
quote: I have recently installed the wine port and have a problem.  Here's my system version:  [root@voyager]=>uname -a FreeBSD voyager.soonet.ca 2.2.2-RELEASE FreeBSD 2.2.2-RELEASE #0: Tue May 20 10:45:24 GMT 1997     jkh@time.cdrom.com:/usr/src/sys/compile/GENERIC  i386 

## 41. CL-RM-427176 | 卷 V12 | 章 0
claim: Yukihiro Nakai 提交 ports/10854 新端口 xfce-common，说明它是 XFCE 的 common configurations，环境栏写 3.1R 配最新的 /usr/ports，结尾写了句 Please enjoy
quote: >Number:         10854 >Category:       ports >Synopsis:       New port: xfce-common >Confidential:   no >Severity:       non-critical >Priority:       low >Responsible:    freebsd-ports >State:          open >Quarter:         >Keywords:        >Date-Required: >Class:          change-request

## 42. CL-RM-428307 | 卷 V12 | 章 0
claim: mjoyner at hq.dyns.cx (Michael Joyner)|实测自述，ogm files
quote: I play them all the time w/o problem on mplayer.  You might wanna look in the mplayer port Makefile, to see and turn on  all the available *options*, most of which I consider Mandatory!  Jason wrote:  > I have installed mplayer nomore than say 2 weeks ago, but it does not 

## 43. CL-RM-428546 | 卷 V12 | 章 0
claim: redchin at gmail.com (Kevin Downey)|实测自述，Joy
quote: So, I got this cheap old used microsoft gamepad of some kind(sidewinder?). It plugs into the "game port" on the sound card. I figure all I will have to do is kldload a module or few to get it running. So kldload joy and nada. Does device joy need to be in the

## 44. CL-RM-428547 | 卷 V12 | 章 0
claim: mat at cnd.mcgill.ca (Mathew Kanner)|实测自述，Joy
quote: On Mar 16, Kevin Downey wrote: > So, I got this cheap old used microsoft gamepad of some > kind(sidewinder?). It plugs into the "game port" on the sound card. I > figure all I will have to do is kldload a module or few to get it > running. So kldload joy and nada. Does device joy need to be in the

## 45. CL-RM-428548 | 卷 V12 | 章 0
claim: redchin at gmail.com (Kevin Downey)|实测自述，Joy
quote: On Wed, 16 Mar 2005 16:57:32 -0500, Mathew Kanner <mat@cnd.mcgill.ca> wrote: > On Mar 16, Kevin Downey wrote: > > So, I got this cheap old used microsoft gamepad of some > > kind(sidewinder?). It plugs into the "game port" on the sound card. I

## 46. CL-RM-428550 | 卷 V12 | 章 0
claim: smithi at nimnet.asn.au (Ian Smith)|实测自述，Joy
quote: On Thu, 17 Mar 2005, Kevin Downey wrote:  > On Wed, 16 Mar 2005 16:57:32 -0500, Mathew Kanner <mat@cnd.mcgill.ca> wrote:  > > On Mar 16, Kevin Downey wrote:  > > > So, I got this cheap old used microsoft gamepad of some  > > > kind(sidewinder?). It plugs into the "game port" on the sound card. I

## 47. CL-RM-433824 | 卷 V12 | 章 0
claim: Jan Beich 报告以 CONFIG_INPUT_JOYDEV 编译 webcamd 仍无法附加 USB 手柄，而 wacom 平板可正常附加
quote: Many linux games and wine provide support only for linux joystick. emulators/joytran helps but some games do not even support more than one keyboard player e.g., Shank.  As devel/linux-js is nowadays broken I've tried to comile webcamd with

## 48. CL-RM-439719 | 卷 V12 | 章 0
claim: Michael Joyner 提 ports/15826 报 gimp1-i18n 分发路径错 unstable 后需插 old 才能下 v1.1.13
quote: >Number:         15826 >Category:       ports >Synopsis:       gimp-i18n port has bad dist file sources >Confidential:   no >Severity:       critical >Priority:       medium >Responsible:    freebsd-ports >State:          open >Quarter:         >Keywords:        >Date-Required:

## 49. CL-RM-441386 | 卷 V12 | 章 0
claim: Michael Joyner 提交 ports/17367，指出 XFree86-aout 端口未建 aout 目录并给出修正
quote: >Number:         17367 >Category:       ports >Synopsis:       The makefile doesn't make the aout lib dir if it doesn't exist >Confidential:   yes >Severity:       serious >Priority:       high >Responsible:    freebsd-ports >State:          open >Quarter:         >Keywords:        >Date-Required:

## 50. CL-RM-447170 | 卷 V12 | 章 0
claim: Alexander Leidinger 指出 XFree Joystick 配置需在 Module 段加载 xf86Jstk.so 才生效
quote: On 30 Oct, Mike Holling wrote:  > programs to use the joystick device correctly is another matter.  Has > anyone used the "Joystick" subsection for "XInput"?  The man pages say it > should be supported but XFree complains that "Joystick" is not a valid > subsection entry.  You need

## 51. CL-RM-477805 | 卷 V12 | 章 0
claim: David Johnson 构建 devel/sdl12 1.2.4 失败并报 SDL_sysjoystick.c 多处无 ucr_data 成员
quote: >Number:         37324 >Category:       ports >Synopsis:       devel/sdl12 1.2.4 broken (new) >Confidential:   no >Severity:       serious >Priority:       medium >Responsible:    freebsd-ports >State:          open >Quarter:         >Keywords:        >Date-Required: >Class:          sw-bug

## 52. CL-RM-484678 | 卷 V12 | 章 0
claim: Kris Kennaway指出4.x也提供sys/joystick.h而machine路径只是符号链接
quote: The following reply was made to PR ports/44291; it has been noted by GNATS.  From: Kris Kennaway <kris@obsecurity.org> To: "Steven G. Kargl" <kargl@troutmask.apl.washington.edu> Cc: FreeBSD-gnats-submit@FreeBSD.ORG Subject: Re: ports/44291: Fix build of x11-toolkits/plib on -current

## 53. CL-RM-484682 | 卷 V12 | 章 0
claim: Steven Kargl 提交替换 js.h 补丁按版本分岔包含 sys 或 machine 下的 joystick 头文件
quote: The following reply was made to PR ports/44291; it has been noted by GNATS.  From: "Steven G. Kargl" <kargl@troutmask.apl.washington.edu> To: Kris Kennaway <kris@obsecurity.org> Cc: FreeBSD-gnats-submit@FreeBSD.ORG Subject: Re: ports/44291: Fix build of x11-toolkits/plib on -current

## 54. CL-21-00439 | 卷 V12 | 章 3
claim: DDJ于2005年将卓越编程奖颁给Guy L. Steele Jr.，表彰其贡献广度：与Gosling和Joy合写Java原始规范、与Sussman共同创建Scheme、拥有30余项专利并设计原始EMACS命令集。
quote: This year's recipient, Guy L. Steele Jr., is unique in that he's receiving this award not necessarily for his focus on a specific language, tool, or operating system, but for the breadth of his contributions over the years.

## 55. CL-RM-289368 | 卷 V12 | 章 3
claim: Eric Joyner 实测 Mark 的 epoch_drain_callbacks 补丁未修复问题，iavf 卸载仍卡住
quote: On Fri, Jan 31, 2020 at 11:44 AM Eric Joyner <erj at freebsd.org> wrote:  > On Wed, Jan 29, 2020 at 7:09 PM Mark Johnston <markj at freebsd.org> wrote: > >> On Thu, Jan 30, 2020 at 02:12:05AM +0100, Hans Petter Selasky wrote: >> > On 2020-01-29 22:44, Eric Joyner wrote:

## 56. CL-RM-069099 | 卷 V12 | 章 4
claim: D.Joyce 报告机器 panic 时把 128MB 内存往 64MB 的根分区转储，空间耗尽后报 SCSI 错误
quote: Why my Alpha get a maching chech or a panic (never sure which one it is) it seems to dump the ram to the root (sd0a).  Then it does something all. . . it's get some constant scrolling error about ncr0:0 something. . anyway, as far as i can tell, the system is trying to dump my 128M

