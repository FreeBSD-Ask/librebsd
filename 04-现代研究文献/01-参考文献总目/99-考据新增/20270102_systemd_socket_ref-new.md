# systemd.socket(5) — Socket unit configuration 引用卡

- **性质**：The systemd project 页面（`https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b251；source_url 四键查重见考据注）
- **source_url**：<https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html>
- **quote（逐字，2 处）**：
  1. Socket units may be used to implement on-demand starting of services, as well as parallelized starting of services.
  2. Note that the daemon software configured for socket activation with socket units needs to be able to accept sockets from systemd, either via systemd's native socket passing interface (see sd_listen_fds(3) for details about the precise protocol used and the order in which the file descriptors are passed) or via traditional inetd(8)-style socket passing (i.e. sockets passed in via standard input and output, using StandardInput=socket in the service file).
- **考据注**：本件是 systemd.socket(5) 手册页（freedesktop.org，systemd 263，HTML；2027-01-02 curl 直取；经 script/_008_1_html2txt.py 抽取：块级元素分段、段内空白归并，引文按抽取文本逐字）。查重：库内 source_url 含 systemd.socket 者零条（既有 systemd 相关为论文、systembsd 邮件与 undeadly 报道），V60 树内无此 URL，故新建。页面记：.socket 单元编码受 systemd 控制与监督的套接字，用于套接字激活；套接字单元可用于服务的按需启动与并行启动；经套接字单元激活的守护软件须能接受来自 systemd 的套接字，或经原生套接字传递接口（sd_listen_fds(3)），或经传统 inetd(8) 式套接字传递（标准输入输出，StandardInput=socket）。
- **考据日期**：2027-01-02（V60 补证批 b251；official_doc／L3）
