# RFC 4254: The Secure Shell (SSH) Connection Protocol 引用卡

- **性质**：T. Ylonen; C. Lonvick（Ed.） 页面（`https://www.rfc-editor.org/rfc/rfc4254.txt`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b257；source_url 四键查重见考据注）
- **source_url**：<https://www.rfc-editor.org/rfc/rfc4254.txt>
- **quote（逐字，2 处）**：
  1. It provides
   interactive login sessions, remote execution of commands, forwarded
   TCP/IP connections, and forwarded X11 connections.
  2. Forwarded TCP/IP channels are independent of any sessions, and
   closing a session channel does not in any way imply that forwarded
   connections should be closed.
- **考据注**：本件是 RFC 4254（SSH 连接协议，2006-01）的文本抓取件（rfc-editor.org，50,338 字节）；库内 source_url 查重 0 行（新源）。记：第 1 节把转发的 TCP/IP 连接与转发的 X11 连接列为连接协议提供的能力；第 7.1 节记 tcpip-forward 全局请求；第 7.2 节记 forwarded-tcpip 与 direct-tcpip 通道，并记转发通道独立于任何会话。
- **考据日期**：2027-01-02（V60 补证批 b257；official_doc／L3）
