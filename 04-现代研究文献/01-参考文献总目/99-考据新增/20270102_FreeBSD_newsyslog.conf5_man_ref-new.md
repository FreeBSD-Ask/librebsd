# NEWSYSLOG.CONF(5)：newsyslog.conf -- system message log rotator configuration file（FreeBSD 15.2 手册页） 引用卡

- **性质**：The FreeBSD Project 页面（`https://man.freebsd.org/cgi/man.cgi?query=newsyslog.conf&sektion=5&format=ascii`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b252；source_url 四键查重见考据注）
- **source_url**：<https://man.freebsd.org/cgi/man.cgi?query=newsyslog.conf&sektion=5&format=ascii>
- **quote（逐字，1 处）**：
  1. Specify the maximum number of archive files which may exist.  This
	     does not consider the current log file.
- **考据注**：FreeBSD 15.2 newsyslog.conf(5) 手册页 ascii 本（2027-01-02 curl 直取，11,339 字节；页脚 FreeBSD 15.2／March 8, 2026）。查重：库内 newsyslog 关键词零条，新建。记：每行五必填栏（logfile_name、owner:group、mode、count、size）与四可选栏（when、flags、path_to_pid_cmd_file、signal）；count 为最大归档数且不计当前文件；size 可带 k/M/G 后缀或星号；when 可为间隔、@时刻或 $D/$W/$M 规格；<compress> 全局压缩方法（none、legacy、bzip2、gzip、xz、zstd）；HISTORY 记本页首见于 FreeBSD 4.10；SEE ALSO 引 RFC3164（C. Lonvick）与 RFC5424（R. Gerhards）。
- **考据日期**：2027-01-02（V60 补证批 b252；official_doc／L3）
