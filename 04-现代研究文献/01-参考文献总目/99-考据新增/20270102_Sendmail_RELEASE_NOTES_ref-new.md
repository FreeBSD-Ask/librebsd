# SENDMAIL RELEASE NOTES 引用卡

- **性质**：Sendmail Consortium 页面（`https://mirrorservice.org/sites/ftp.sendmail.org/pub/sendmail/RELEASE_NOTES`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b238；source_url 四键查重见考据注）
- **source_url**：<https://mirrorservice.org/sites/ftp.sendmail.org/pub/sendmail/RELEASE_NOTES>
- **quote（逐字，4 处）**：
  1. Avoid memory corruption problems resulting from bogus .cf files.
		Problem found by Michal Zalewski.
  2. 8.1C/8.1B	1993/06/27
	Serious security bug fix: it was possible to read any file on
		the system, regardless of ownership and permissions.
	If a subroutine returns a fully qualified address, return it
		immediately instead of feeding it back into rewriting.
		This fixes a problem with mailertable lookups.
	CONFIG: fix some M4 frotz (concat => CONCAT)
  3. 8.1A/8.1A	1993/06/08
	Another mailertable fix....

8.1/8.1		1993/06/07
	4.4BSD freeze.  No semantic changes.
  4. CONFIG: Don't have .mc files include(../m4/cf.m4) -- instead,
		put this on the m4 command line.  On GNU m4 (which
		supports the __file__ primitive) you can run m4 in an
		arbitrary directory -- use either:
			m4 ${CFDIR}/m4/cf.m4 config.mc > config.cf
		or
			m4 -I${CFDIR} m4/cf.m4 config.mc > config.cf
- **考据注**：本件是 ftp.sendmail.org 的 RELEASE_NOTES 的镜像文本（mirrorservice.org，纯文本，累积自 8.1 至 8.18.2）。查重：库内无此 URL。文件记 8.1C/8.1B（1993/06/27）首见 M4 配置条目、8.1（1993/06/07）为 4.4BSD 冻结版、8.7（1995/09/16）重整 .mc 引用 cf.m4 的方式，及 8.12.1 修复 bogus .cf 文件所致内存损坏。
- **考据日期**：2027-01-02（V60 补证批 b238；official_doc／L3）
