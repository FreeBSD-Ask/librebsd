# 4.3BSD termcap 源文件（termcap.src 5.28，1986-06-07，TUHS 收录） 引用卡

- **性质**：The Regents of the University of California 页面（`https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/etc/termcap`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b224；source_url 四键查重见考据注）
- **source_url**：<https://www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/etc/termcap>
- **quote（逐字，5 处）**：
  1. # If you absolutely MUST check for a specific terminal (this is discouraged)
# check for the 2nd entry (the canonical form) since all other codes are
# subject to change.  The two letter codes are there for version 6 and are
# EXTREMELY subject to change, or even to go away if version 6 becomes for
# all practical purposes obsolete.  We would much rather put in special
  2. d0|vt100|vt100-am|vt100am|dec vt100:\
:do=^J:co#80:li#24:cl=50\E[;H\E[2J:sf=5\ED:\
  3. #
# I am unsure about the padding requirements listed here.  I have heard
# a claim that the vt100 needs no padding.  It's possible that it needs
# padding only if the xon/xoff switch is off.  For UNIX, this switch
  4. :do=^J:le=^H:bs:co#132:hc:os:am:\
:pt:is=\Ec:k0=\EOP:k1=\EOQ:k2=\EOR:k3=\EOS:kb=^H:
dh|vt50h|dec vt50h:\
:do=^J:le=^H:bs:cd=\EJ:ce=\EK:cl=\EH\EJ:cm=\EY%+ %+ :\
  5. :is=\EP`+x~M\E\\\E[m\E7\E[60;0;0;40p\E[3g\E[f\E[8a\EH\E[8a\EH\E[8a\EH\E[8a\EH\E[8a\EH\E[8a\EH\E[8a\EH\E[8a\EH\E[8a\EH\E8\E[>6h\E[1Q:\
:li#40:tc=aaa-unk:
NK|aaa-48|ann arbor ambassador/48 lines:\
:ti=\E[2J\E[48;0;0;48p:te=\E[60;0;0;48p\E[48;1H\E[J:\
- **考据注**：TUHS 源码树 4.3BSD/etc/termcap 的 pre 段原文（文件头 @(#)termcap.src 5.28 (Berkeley) 6/7/86；2027-01-01 curl 直取）。查重：库内 4.3BSD/etc/termcap 零行，故新建。记文件头命名约定、两字符码为 version 6 而设并“极易变动”、vt100 的 am／nam／w／w-nam 四条、aaa-60 的 li#60。引文保留源文件原样（含行末反斜杠续行与转义）。
- **考据日期**：2027-01-01（V60 补证批 b224；official_doc／L3）
