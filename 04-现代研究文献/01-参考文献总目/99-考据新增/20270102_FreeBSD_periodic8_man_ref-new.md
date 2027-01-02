# PERIODIC(8)：periodic -- run periodic system functions（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=periodic&sektion=8&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b250；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=periodic&sektion=8&format=ascii>
- **quote（逐字，3 处）**：
  1. The periodic utility is intended to be called by cron(8) to execute shell
     scripts located in the specified directory.
  2. The periodic utility first appeared in FreeBSD 3.0.
  3. # do daily/weekly/monthly maintenance
	   0	  2	  *	  *	  *	  root	  periodic daily
	   0	  3	  *	  *	  6	  root	  periodic weekly
	   0	  5	  1	  *	  *	  root	  periodic monthly
- **考据注**：FreeBSD 15.2 periodic(8) 手册页 ascii 本（2027-01-02 curl 直取，5,950 字节；页脚 FreeBSD 15.2／June 18, 2020；作者 Paul Traina、Brian Somers）。查重：库内 periodic(8) 关键词零条，新建。记：periodic 意在由 cron(8) 调用，执行指定目录的 shell 脚本；参数 daily／weekly／monthly／security／directory；脚本退出码 0／1／2／>2 与屏蔽变量；HISTORY 记首见于 FreeBSD 3.0；示例系统 crontab 行 daily／weekly／monthly 三档。
- **考据日期**：2027-01-02（V60 补证批 b250；official_doc／L3）
