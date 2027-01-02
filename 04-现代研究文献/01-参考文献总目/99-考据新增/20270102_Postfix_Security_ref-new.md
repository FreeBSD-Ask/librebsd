# Postfix Overview - Security 引用卡

- **性质**：Wietse Venema 页面（`https://www.postfix.org/security.html`）
- **数据库**：新建 ref（2027-01-02 V60 补证批 b240；source_url 四键查重见考据注）
- **source_url**：<https://www.postfix.org/security.html>
- **quote（逐字，3 处）**：
  1. By definition, mail software processes information from potentially
untrusted sources. Therefore, mail software must be written with
great care, even when it runs with user privileges, and even when
it does not talk directly to a network.
  2. Postfix uses separate processes to insulate activities from each
other. In particular, there is no direct path from the network to
the security-sensitive local delivery programs. An intruder first
has to break through multiple programs. Some parts of the Postfix
system are multi-threaded. However, all programs that interact with
the outside world are single-threaded. Separate processes give
better insulation than multiple threads within a shared address
space.
  3. No Postfix program is set-uid. Introducing the concept was
the biggest mistake made in UNIX history. Set-uid (and its
weaker cousin, set-gid) causes more trouble than it is worth.
- **考据注**：本件是 Postfix 旧版 Overview 的 Security 页（security.html；页面注不再维护，为旧链接保留）。查重：库内 postfix.org 的 source_url 零条，故新建。HTML 经 b211 抽取器转文本，引文按抽取文本逐字。页面记：邮件软件处理潜在不可信来源的信息，须极为审慎；初始版本去注释后约 30 000 行；安全以多层防线控制损害；Least privilege／Insulation／Controlled environment／Set-uid／Trust 各节；Insulation 节称分离进程优于共享地址空间的多线程；Set-uid 节称没有任何 Postfix 程序是 set-uid。
- **考据日期**：2027-01-02（V60 补证批 b240；official_doc／L3）
