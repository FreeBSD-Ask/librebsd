# capfile(5) — NetBSD 手册页（termcap 格式说明） 引用卡

- **性质**：The NetBSD Project 页面（`https://man.netbsd.org/termcap.5`）
- **数据库**：新建 ref（2027-01-01 V60 补证批 b216；source_url 四键查重见考据注）
- **source_url**：<https://man.netbsd.org/termcap.5>
- **quote（逐字，2 处）**：
  1. capfile describes the format of capability database files, made popular by termcap. termcap itself has been superseded by terminfo(5), which contains equivalent termcap capabilities, and this page exists solely to document the termcap format as it is still used by other programs such as rtadvd.conf(5).
  2. Entries in capfile consist of a number of `:'-separated fields. The first entry for each record gives the names that are known for the record, separated by `|' characters. By convention, the last name is usually a comment and is not intended as a lookup tag. The entry must be terminated by the `:' character.
- **考据注**：本件为 NetBSD 手册页服务 man.netbsd.org 的 termcap.5 请求所渲染的 CAPFILE(5) 页面；页面明言 termcap 已被 terminfo(5) 取代，此页仅存以说明仍被 rtadvd.conf(5) 等程序使用的 termcap 格式。查重：库内无 man.netbsd.org/termcap 条目，故新建。HTML 抽取后连续空白与换行并作单空格，引文逐字未改。
- **考据日期**：2027-01-01（V60 补证批 b216；official_doc／L3）
